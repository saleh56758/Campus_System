from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Avg, Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import (
    AnnouncementForm,
    AssignmentForm,
    AttendanceForm,
    CourseForm,
    DepartmentForm,
    EnrollmentForm,
    GradeSubmissionForm,
    SubmissionForm,
    UserProfileForm,
)
from .models import Announcement, Assignment, AttendanceRecord, Course, Department, Enrollment, Profile, Submission
from .utils import role_for, role_required


def landing(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    return render(request, "core/landing.html")


@login_required
def dashboard(request):
    role = role_for(request.user)
    now = timezone.now()
    courses = Course.objects.select_related("teacher", "department")
    if role == Profile.TEACHER and not request.user.is_superuser:
        courses = courses.filter(teacher=request.user)
    elif role == Profile.STUDENT:
        courses = courses.filter(enrollments__student=request.user, enrollments__status=Enrollment.ACTIVE)

    assignments = Assignment.objects.select_related("course").filter(course__in=courses)
    announcements = Announcement.objects.select_related("course", "created_by").filter(
        Q(audience=Announcement.GENERAL) | Q(course__in=courses)
    )[:5]
    stats = {
        "users": User.objects.count(),
        "courses": courses.distinct().count(),
        "assignments": assignments.count(),
        "pending": assignments.filter(due_date__gte=now, status=Assignment.PUBLISHED).count(),
        "departments": Department.objects.count(),
    }
    return render(
        request,
        "core/dashboard.html",
        {
            "role": role,
            "stats": stats,
            "courses": courses.distinct()[:6],
            "assignments": assignments.order_by("due_date")[:6],
            "announcements": announcements,
            "recent_submissions": Submission.objects.select_related("assignment", "student").filter(
                assignment__course__in=courses
            )[:6],
        },
    )


@login_required
def course_list(request):
    query = request.GET.get("q", "")
    courses = Course.objects.select_related("teacher", "department").annotate(student_total=Count("enrollments"))
    role = role_for(request.user)
    if role == Profile.TEACHER and not request.user.is_superuser:
        courses = courses.filter(teacher=request.user)
    elif role == Profile.STUDENT:
        courses = courses.filter(enrollments__student=request.user, enrollments__status=Enrollment.ACTIVE)
    if query:
        courses = courses.filter(Q(code__icontains=query) | Q(title__icontains=query) | Q(department__name__icontains=query))
    return render(request, "core/course_list.html", {"courses": courses, "query": query})


@login_required
def course_detail(request, pk):
    course = get_object_or_404(Course.objects.select_related("teacher", "department"), pk=pk)
    role = role_for(request.user)
    enrolled = Enrollment.objects.filter(course=course, student=request.user, status=Enrollment.ACTIVE).exists()
    if role == Profile.STUDENT and not enrolled:
        messages.error(request, "Enroll in the course before opening its workspace.")
        return redirect("catalog")
    return render(
        request,
        "core/course_detail.html",
        {
            "course": course,
            "assignments": course.assignments.all(),
            "enrollments": course.enrollments.select_related("student", "student__profile"),
            "attendance": course.attendance.select_related("student")[:12],
            "can_manage": request.user.is_superuser or role in {Profile.ADMIN, Profile.TEACHER},
        },
    )


@login_required
def catalog(request):
    enrolled_ids = set(
        Enrollment.objects.filter(student=request.user, status=Enrollment.ACTIVE).values_list("course_id", flat=True)
    )
    courses = Course.objects.filter(status=Course.ACTIVE).select_related("teacher", "department")
    return render(request, "core/catalog.html", {"courses": courses, "enrolled_ids": enrolled_ids})


@login_required
def enroll_self(request, pk):
    course = get_object_or_404(Course, pk=pk, status=Course.ACTIVE)
    enrollment, created = Enrollment.objects.get_or_create(student=request.user, course=course)
    enrollment.status = Enrollment.ACTIVE if course.enrolled_count < course.capacity else Enrollment.WAITLISTED
    enrollment.save()
    messages.success(request, f"{'Enrolled in' if enrollment.status == Enrollment.ACTIVE else 'Waitlisted for'} {course.code}.")
    return redirect("course_detail", pk=course.pk)


@role_required(Profile.ADMIN)
def manage_users(request):
    users = User.objects.select_related("profile", "profile__department").filter(is_superuser=False)
    return render(request, "core/manage_users.html", {"users": users})


@role_required(Profile.ADMIN)
def user_form(request, pk=None):
    profile = get_object_or_404(Profile, pk=pk) if pk else None
    form = UserProfileForm(request.POST or None, instance=profile, user_instance=profile.user if profile else None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "User profile saved.")
        return redirect("manage_users")
    return render(request, "core/form.html", {"form": form, "title": "User Profile"})


@role_required(Profile.ADMIN)
def department_list(request):
    departments = Department.objects.annotate(course_count=Count("courses"), people_count=Count("people"))
    return render(request, "core/departments.html", {"departments": departments})


@role_required(Profile.ADMIN)
def department_form(request, pk=None):
    item = get_object_or_404(Department, pk=pk) if pk else None
    form = DepartmentForm(request.POST or None, instance=item)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Department saved.")
        return redirect("departments")
    return render(request, "core/form.html", {"form": form, "title": "Department"})


@role_required(Profile.ADMIN)
def course_form(request, pk=None):
    course = get_object_or_404(Course, pk=pk) if pk else None
    form = CourseForm(request.POST or None, instance=course)
    if request.method == "POST" and form.is_valid():
        saved = form.save()
        messages.success(request, "Course saved.")
        return redirect("course_detail", pk=saved.pk)
    return render(request, "core/form.html", {"form": form, "title": "Course"})


@role_required(Profile.ADMIN)
def enrollment_form(request):
    form = EnrollmentForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Enrollment saved.")
        return redirect("courses")
    return render(request, "core/form.html", {"form": form, "title": "Enrollment"})


@role_required(Profile.ADMIN, Profile.TEACHER)
def assignment_form(request, pk=None):
    assignment = get_object_or_404(Assignment, pk=pk) if pk else None
    form = AssignmentForm(request.POST or None, instance=assignment, teacher=request.user)
    if request.method == "POST" and form.is_valid():
        item = form.save(commit=False)
        if not item.pk:
            item.created_by = request.user
        item.save()
        messages.success(request, "Assignment saved.")
        return redirect("course_detail", pk=item.course.pk)
    return render(request, "core/form.html", {"form": form, "title": "Assignment"})


@login_required
def assignment_detail(request, pk):
    assignment = get_object_or_404(Assignment.objects.select_related("course", "course__teacher"), pk=pk)
    submission = Submission.objects.filter(assignment=assignment, student=request.user).first()
    return render(
        request,
        "core/assignment_detail.html",
        {"assignment": assignment, "submission": submission, "submissions": assignment.submissions.select_related("student")},
    )


@login_required
def submit_assignment(request, pk):
    assignment = get_object_or_404(Assignment, pk=pk, status=Assignment.PUBLISHED)
    form = SubmissionForm(request.POST or None, instance=Submission.objects.filter(assignment=assignment, student=request.user).first())
    if request.method == "POST" and form.is_valid():
        submission = form.save(commit=False)
        submission.assignment = assignment
        submission.student = request.user
        submission.save()
        messages.success(request, "Submission saved.")
        return redirect("assignment_detail", pk=assignment.pk)
    return render(request, "core/form.html", {"form": form, "title": f"Submit {assignment.title}"})


@role_required(Profile.ADMIN, Profile.TEACHER)
def grade_submission(request, pk):
    submission = get_object_or_404(Submission.objects.select_related("assignment", "assignment__course"), pk=pk)
    form = GradeSubmissionForm(request.POST or None, instance=submission)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Grade and feedback saved.")
        return redirect("assignment_detail", pk=submission.assignment.pk)
    return render(request, "core/form.html", {"form": form, "title": "Grade Submission"})


@role_required(Profile.ADMIN, Profile.TEACHER)
def attendance_form(request):
    form = AttendanceForm(request.POST or None, teacher=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Attendance recorded.")
        return redirect("reports")
    return render(request, "core/form.html", {"form": form, "title": "Attendance"})


@login_required
def announcements(request):
    items = Announcement.objects.select_related("course", "created_by")
    return render(request, "core/announcements.html", {"announcements": items})


@role_required(Profile.ADMIN, Profile.TEACHER)
def announcement_form(request):
    form = AnnouncementForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        item = form.save(commit=False)
        item.created_by = request.user
        item.save()
        messages.success(request, "Announcement published.")
        return redirect("announcements")
    return render(request, "core/form.html", {"form": form, "title": "Announcement"})


@login_required
def reports(request):
    role = role_for(request.user)
    courses = Course.objects.all()
    if role == Profile.TEACHER and not request.user.is_superuser:
        courses = courses.filter(teacher=request.user)
    elif role == Profile.STUDENT:
        courses = courses.filter(enrollments__student=request.user)
    submission_stats = Submission.objects.filter(assignment__course__in=courses).aggregate(avg=Avg("marks_obtained"))
    attendance = AttendanceRecord.objects.filter(course__in=courses).values("status").annotate(total=Count("id"))
    return render(
        request,
        "core/reports.html",
        {
            "courses": courses.annotate(total_students=Count("enrollments"), total_assignments=Count("assignments")),
            "submission_average": submission_stats["avg"],
            "attendance": attendance,
        },
    )
