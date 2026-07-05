from django.contrib import admin

from .models import (
    Announcement,
    Assignment,
    AttendanceRecord,
    Course,
    Department,
    Enrollment,
    Profile,
    Submission,
)


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "role", "department", "student_id", "employee_id")
    list_filter = ("role", "department")
    search_fields = ("user__username", "user__first_name", "user__last_name", "student_id", "employee_id")


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "head")
    search_fields = ("code", "name")


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("code", "title", "department", "teacher", "semester", "status", "capacity")
    list_filter = ("department", "status", "semester")
    search_fields = ("code", "title", "teacher__username")


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ("student", "course", "status", "enrolled_on")
    list_filter = ("status", "course")
    search_fields = ("student__username", "course__code")


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ("title", "course", "due_date", "total_marks", "status")
    list_filter = ("status", "course")
    search_fields = ("title", "course__code")


@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    list_display = ("assignment", "student", "submitted_on", "marks_obtained")
    list_filter = ("assignment__course",)
    search_fields = ("student__username", "assignment__title")


@admin.register(AttendanceRecord)
class AttendanceRecordAdmin(admin.ModelAdmin):
    list_display = ("course", "student", "date", "status")
    list_filter = ("course", "status", "date")


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ("title", "audience", "course", "created_by", "created_at")
    list_filter = ("audience", "course")

# Register your models here.
