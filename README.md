# CampusSphere LMS

A Django-based Smart Campus Management System built from the supplied SCMS/LMS requirements and extended into a fuller academic platform.

## Features

- Role-based dashboards for Admin, Teacher, and Student
- Django authentication and protected routes
- Department and user management
- Course catalog and student enrollment
- Course workspaces with teacher, students, assignments, and attendance
- Assignment publishing, student submissions, grading, and feedback
- Attendance recording
- Campus-wide and course announcements
- Academic reports for course load, submissions, grades, and attendance
- Seeded demo data for quick testing

## Demo Login

All demo accounts use:

```text
Campus@123
```

Accounts:

- `admin`
- `teacher`
- `teacher2`
- `student`
- `student2`

## Run

```powershell
python manage.py migrate
python manage.py seed_campus
python manage.py runserver
```

Then open `http://127.0.0.1:8000/`.
