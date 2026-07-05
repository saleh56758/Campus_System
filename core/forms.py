from django import forms
from django.contrib.auth.models import User
from django.utils import timezone

from .models import Announcement, Assignment, AttendanceRecord, Course, Department, Enrollment, Profile, Submission


class DateTimeInput(forms.DateTimeInput):
    input_type = "datetime-local"


class DateInput(forms.DateInput):
    input_type = "date"


class StyledModelForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            widget = field.widget
            if isinstance(widget, forms.CheckboxInput):
                widget.attrs.setdefault("class", "form-check-input")
            elif isinstance(widget, forms.Select):
                widget.attrs.setdefault("class", "form-select")
            else:
                widget.attrs.setdefault("class", "form-control")


class UserProfileForm(forms.ModelForm):
    first_name = forms.CharField(max_length=150)
    last_name = forms.CharField(max_length=150, required=False)
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput, required=False)

    class Meta:
        model = Profile
        fields = ["role", "department", "phone", "student_id", "employee_id"]

    def __init__(self, *args, **kwargs):
        self.user_instance = kwargs.pop("user_instance", None)
        super().__init__(*args, **kwargs)
        for name in ["first_name", "last_name", "email"]:
            self.fields[name].widget.attrs["class"] = "form-control"
        self.fields["password"].widget.attrs["class"] = "form-control"
        for field in self.fields.values():
            if isinstance(field.widget, forms.Select):
                field.widget.attrs["class"] = "form-select"
            else:
                field.widget.attrs.setdefault("class", "form-control")
        if self.user_instance:
            self.fields["first_name"].initial = self.user_instance.first_name
            self.fields["last_name"].initial = self.user_instance.last_name
            self.fields["email"].initial = self.user_instance.email

    def save(self, commit=True):
        profile = super().save(commit=False)
        if self.user_instance:
            user = self.user_instance
        else:
            base = (self.cleaned_data["email"].split("@")[0] or self.cleaned_data["first_name"]).lower()
            username = base
            counter = 1
            while User.objects.filter(username=username).exists():
                counter += 1
                username = f"{base}{counter}"
            user = User(username=username)
        user.first_name = self.cleaned_data["first_name"]
        user.last_name = self.cleaned_data["last_name"]
        user.email = self.cleaned_data["email"]
        if self.cleaned_data.get("password"):
            user.set_password(self.cleaned_data["password"])
        elif not user.pk:
            user.set_password("Campus@123")
        if commit:
            user.save()
            profile.user = user
            profile.avatar_initials = f"{user.first_name[:1]}{user.last_name[:1]}".upper() or user.username[:2].upper()
            profile.save()
        return profile


class DepartmentForm(StyledModelForm):
    class Meta:
        model = Department
        fields = ["name", "code", "head"]


class CourseForm(StyledModelForm):
    class Meta:
        model = Course
        fields = ["code", "title", "description", "credit_hours", "department", "teacher", "semester", "status", "capacity"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["teacher"].queryset = User.objects.filter(profile__role=Profile.TEACHER)


class EnrollmentForm(StyledModelForm):
    class Meta:
        model = Enrollment
        fields = ["student", "course", "status"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["student"].queryset = User.objects.filter(profile__role=Profile.STUDENT)


class AssignmentForm(StyledModelForm):
    class Meta:
        model = Assignment
        fields = ["course", "title", "description", "due_date", "total_marks", "weight_percent", "status"]
        widgets = {"due_date": DateTimeInput()}

    def __init__(self, *args, **kwargs):
        teacher = kwargs.pop("teacher", None)
        super().__init__(*args, **kwargs)
        if teacher and not teacher.is_superuser:
            self.fields["course"].queryset = Course.objects.filter(teacher=teacher)
        if not self.initial.get("due_date") and not self.instance.pk:
            self.initial["due_date"] = timezone.now().replace(hour=23, minute=59).strftime("%Y-%m-%dT%H:%M")


class SubmissionForm(StyledModelForm):
    class Meta:
        model = Submission
        fields = ["answer_text", "attachment_url"]


class GradeSubmissionForm(StyledModelForm):
    class Meta:
        model = Submission
        fields = ["marks_obtained", "feedback"]


class AttendanceForm(StyledModelForm):
    class Meta:
        model = AttendanceRecord
        fields = ["course", "student", "date", "status", "note"]
        widgets = {"date": DateInput()}

    def __init__(self, *args, **kwargs):
        teacher = kwargs.pop("teacher", None)
        super().__init__(*args, **kwargs)
        courses = Course.objects.all()
        if teacher and not teacher.is_superuser:
            courses = courses.filter(teacher=teacher)
        self.fields["course"].queryset = courses
        self.fields["student"].queryset = User.objects.filter(profile__role=Profile.STUDENT)


class AnnouncementForm(StyledModelForm):
    class Meta:
        model = Announcement
        fields = ["title", "body", "audience", "course"]
