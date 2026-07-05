from django.conf import settings
from django.db import models
from django.urls import reverse


class Department(models.Model):
    name = models.CharField(max_length=120, unique=True)
    code = models.CharField(max_length=20, unique=True)
    head = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="headed_departments",
    )

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.code} - {self.name}"


class Profile(models.Model):
    ADMIN = "admin"
    TEACHER = "teacher"
    STUDENT = "student"
    ROLE_CHOICES = [
        (ADMIN, "Admin"),
        (TEACHER, "Teacher"),
        (STUDENT, "Student"),
    ]

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=STUDENT)
    department = models.ForeignKey(
        Department, on_delete=models.SET_NULL, null=True, blank=True, related_name="people"
    )
    phone = models.CharField(max_length=30, blank=True)
    student_id = models.CharField(max_length=30, blank=True)
    employee_id = models.CharField(max_length=30, blank=True)
    avatar_initials = models.CharField(max_length=4, blank=True)

    class Meta:
        ordering = ["user__first_name", "user__last_name"]

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} ({self.get_role_display()})"


class Course(models.Model):
    ACTIVE = "active"
    ARCHIVED = "archived"
    STATUS_CHOICES = [(ACTIVE, "Active"), (ARCHIVED, "Archived")]

    code = models.CharField(max_length=20, unique=True)
    title = models.CharField(max_length=160)
    description = models.TextField(blank=True)
    credit_hours = models.PositiveSmallIntegerField(default=3)
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name="courses")
    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="teaching_courses"
    )
    semester = models.CharField(max_length=40, default="Spring 2026")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=ACTIVE)
    capacity = models.PositiveIntegerField(default=45)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["code"]

    def __str__(self):
        return f"{self.code} - {self.title}"

    def get_absolute_url(self):
        return reverse("course_detail", args=[self.pk])

    @property
    def enrolled_count(self):
        return self.enrollments.filter(status=Enrollment.ACTIVE).count()


class Enrollment(models.Model):
    ACTIVE = "active"
    WAITLISTED = "waitlisted"
    DROPPED = "dropped"
    STATUS_CHOICES = [(ACTIVE, "Active"), (WAITLISTED, "Waitlisted"), (DROPPED, "Dropped")]

    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="enrollments")
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="enrollments")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=ACTIVE)
    enrolled_on = models.DateField(auto_now_add=True)

    class Meta:
        unique_together = ("student", "course")
        ordering = ["course__code"]

    def __str__(self):
        return f"{self.student} -> {self.course}"


class Assignment(models.Model):
    DRAFT = "draft"
    PUBLISHED = "published"
    CLOSED = "closed"
    STATUS_CHOICES = [(DRAFT, "Draft"), (PUBLISHED, "Published"), (CLOSED, "Closed")]

    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="assignments")
    title = models.CharField(max_length=180)
    description = models.TextField()
    due_date = models.DateTimeField()
    total_marks = models.PositiveIntegerField(default=100)
    weight_percent = models.PositiveSmallIntegerField(default=10)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=PUBLISHED)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="created_assignments")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["due_date"]

    def __str__(self):
        return self.title


class Submission(models.Model):
    assignment = models.ForeignKey(Assignment, on_delete=models.CASCADE, related_name="submissions")
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="submissions")
    answer_text = models.TextField()
    attachment_url = models.URLField(blank=True)
    submitted_on = models.DateTimeField(auto_now_add=True)
    marks_obtained = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    feedback = models.TextField(blank=True)

    class Meta:
        unique_together = ("assignment", "student")
        ordering = ["-submitted_on"]

    def __str__(self):
        return f"{self.assignment} by {self.student}"

    @property
    def percentage(self):
        if self.marks_obtained is None or not self.assignment.total_marks:
            return None
        return round(float(self.marks_obtained) / self.assignment.total_marks * 100, 1)


class AttendanceRecord(models.Model):
    PRESENT = "present"
    ABSENT = "absent"
    LATE = "late"
    EXCUSED = "excused"
    STATUS_CHOICES = [
        (PRESENT, "Present"),
        (ABSENT, "Absent"),
        (LATE, "Late"),
        (EXCUSED, "Excused"),
    ]

    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="attendance")
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="attendance")
    date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    note = models.CharField(max_length=160, blank=True)

    class Meta:
        unique_together = ("course", "student", "date")
        ordering = ["-date"]

    def __str__(self):
        return f"{self.course} {self.student} {self.date}"


class Announcement(models.Model):
    GENERAL = "general"
    COURSE = "course"
    AUDIENCE_CHOICES = [(GENERAL, "Whole Campus"), (COURSE, "Course")]

    title = models.CharField(max_length=180)
    body = models.TextField()
    audience = models.CharField(max_length=20, choices=AUDIENCE_CHOICES, default=GENERAL)
    course = models.ForeignKey(Course, on_delete=models.CASCADE, null=True, blank=True, related_name="announcements")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="announcements")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title

# Create your models here.
