from datetime import timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

from core.models import Announcement, Assignment, AttendanceRecord, Course, Department, Enrollment, Profile, Submission


PASSWORD = "Campus@123"


class Command(BaseCommand):
    help = "Seed the Smart Campus Management System with demo LMS data."

    def handle(self, *args, **options):
        cs, _ = Department.objects.get_or_create(code="CS", defaults={"name": "Computer Science"})
        se, _ = Department.objects.get_or_create(code="SE", defaults={"name": "Software Engineering"})
        ai, _ = Department.objects.get_or_create(code="AI", defaults={"name": "Artificial Intelligence"})

        admin = self.user("admin", "Campus", "Admin", "admin@campus.test", Profile.ADMIN, cs, is_staff=True, is_superuser=True)
        teacher = self.user("teacher", "Ayesha", "Khan", "teacher@campus.test", Profile.TEACHER, se, employee_id="FAC-102")
        teacher2 = self.user("teacher2", "Bilal", "Ahmed", "bilal@campus.test", Profile.TEACHER, ai, employee_id="FAC-204")
        student = self.user("student", "M Hassaan", "Saleh", "student@campus.test", Profile.STUDENT, se, student_id="F23BDOCS1E02133")
        student2 = self.user("student2", "Sara", "Naveed", "sara@campus.test", Profile.STUDENT, cs, student_id="F23BDOCS1E02134")

        cs.head = admin
        cs.save()
        se.head = teacher
        se.save()
        ai.head = teacher2
        ai.save()

        courses = [
            self.course("WEB-301", "Web Engineering", se, teacher, "Django, HTTP, authentication, forms, and web application design."),
            self.course("DB-220", "Database Systems", cs, teacher, "Relational design, SQL, normalization, indexing, and reporting."),
            self.course("AI-210", "Applied AI for Campus Systems", ai, teacher2, "Practical AI features, recommendations, analytics, and responsible automation."),
        ]
        for course in courses:
            Enrollment.objects.get_or_create(student=student, course=course)
        Enrollment.objects.get_or_create(student=student2, course=courses[0])
        Enrollment.objects.get_or_create(student=student2, course=courses[1])

        a1 = self.assignment(courses[0], "LMS Feature Proposal", "Submit a short proposal for an LMS module with actors, workflow, and data model.", teacher, 7, 50)
        a2 = self.assignment(courses[0], "Django CRUD Lab", "Build CRUD screens with validation and role-aware permissions.", teacher, 14, 100)
        self.assignment(courses[1], "Normalization Worksheet", "Normalize a university registration table to 3NF.", teacher, 5, 40)
        self.assignment(courses[2], "AI Ethics Reflection", "Write a reflection about safe AI assistance in academic systems.", teacher2, 10, 30)

        Submission.objects.get_or_create(
            assignment=a1,
            student=student,
            defaults={"answer_text": "My proposal focuses on attendance analytics and assignment feedback loops.", "marks_obtained": 43, "feedback": "Strong scope and clear actors."},
        )
        Submission.objects.get_or_create(
            assignment=a2,
            student=student2,
            defaults={"answer_text": "CRUD lab submitted with screenshots and model notes.", "marks_obtained": 86, "feedback": "Good implementation. Improve validation messages."},
        )

        today = timezone.localdate()
        for offset, status in enumerate([AttendanceRecord.PRESENT, AttendanceRecord.LATE, AttendanceRecord.PRESENT]):
            AttendanceRecord.objects.get_or_create(course=courses[0], student=student, date=today - timedelta(days=offset), defaults={"status": status})
        AttendanceRecord.objects.get_or_create(course=courses[0], student=student2, date=today, defaults={"status": AttendanceRecord.ABSENT, "note": "No prior notice"})

        Announcement.objects.get_or_create(
            title="Semester project milestones published",
            defaults={"body": "Project proposal, prototype, testing, and final presentation checkpoints are now visible.", "created_by": admin},
        )
        Announcement.objects.get_or_create(
            title="Web Engineering lab moved",
            course=courses[0],
            defaults={"body": "This week's lab will be held in Lab 4 with extended support hours.", "audience": Announcement.COURSE, "created_by": teacher},
        )

        self.stdout.write(self.style.SUCCESS("CampusSphere seeded. Login with admin, teacher, or student and password Campus@123."))

    def user(self, username, first, last, email, role, department, student_id="", employee_id="", is_staff=False, is_superuser=False):
        user, created = User.objects.get_or_create(username=username, defaults={"email": email, "first_name": first, "last_name": last})
        user.email = email
        user.first_name = first
        user.last_name = last
        user.is_staff = is_staff or is_superuser
        user.is_superuser = is_superuser
        user.set_password(PASSWORD)
        user.save()
        profile, _ = Profile.objects.get_or_create(user=user)
        profile.role = role
        profile.department = department
        profile.student_id = student_id
        profile.employee_id = employee_id
        profile.phone = "+92 300 0000000"
        profile.avatar_initials = f"{first[:1]}{last[:1]}".upper()
        profile.save()
        return user

    def course(self, code, title, department, teacher, description):
        course, _ = Course.objects.get_or_create(code=code, defaults={"title": title, "department": department, "teacher": teacher})
        course.title = title
        course.department = department
        course.teacher = teacher
        course.description = description
        course.semester = "Spring 2026"
        course.capacity = 45
        course.save()
        return course

    def assignment(self, course, title, description, teacher, days, marks):
        item, _ = Assignment.objects.get_or_create(
            course=course,
            title=title,
            defaults={
                "description": description,
                "due_date": timezone.now() + timedelta(days=days),
                "total_marks": marks,
                "created_by": teacher,
            },
        )
        return item
