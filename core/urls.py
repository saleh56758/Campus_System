from django.urls import path

from . import views

urlpatterns = [
    path("", views.landing, name="landing"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("courses/", views.course_list, name="courses"),
    path("courses/new/", views.course_form, name="course_new"),
    path("courses/<int:pk>/", views.course_detail, name="course_detail"),
    path("courses/<int:pk>/edit/", views.course_form, name="course_edit"),
    path("catalog/", views.catalog, name="catalog"),
    path("catalog/<int:pk>/enroll/", views.enroll_self, name="enroll_self"),
    path("users/", views.manage_users, name="manage_users"),
    path("users/new/", views.user_form, name="user_new"),
    path("users/<int:pk>/edit/", views.user_form, name="user_edit"),
    path("departments/", views.department_list, name="departments"),
    path("departments/new/", views.department_form, name="department_new"),
    path("departments/<int:pk>/edit/", views.department_form, name="department_edit"),
    path("enrollments/new/", views.enrollment_form, name="enrollment_new"),
    path("assignments/new/", views.assignment_form, name="assignment_new"),
    path("assignments/<int:pk>/", views.assignment_detail, name="assignment_detail"),
    path("assignments/<int:pk>/edit/", views.assignment_form, name="assignment_edit"),
    path("assignments/<int:pk>/submit/", views.submit_assignment, name="submit_assignment"),
    path("submissions/<int:pk>/grade/", views.grade_submission, name="grade_submission"),
    path("attendance/new/", views.attendance_form, name="attendance_new"),
    path("announcements/", views.announcements, name="announcements"),
    path("announcements/new/", views.announcement_form, name="announcement_new"),
    path("reports/", views.reports, name="reports"),
]
