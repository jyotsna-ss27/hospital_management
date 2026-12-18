from django.urls import path

from . import views

urlpatterns = [
    path("", views.DashboardView.as_view(), name="dashboard"),
    path("departments/", views.DepartmentListView.as_view(), name="department-list"),
    path("departments/add/", views.DepartmentCreateView.as_view(), name="department-create"),
    path("departments/<int:pk>/edit/", views.DepartmentUpdateView.as_view(), name="department-update"),
    path("departments/<int:pk>/delete/", views.DepartmentDeleteView.as_view(), name="department-delete"),
    path("doctors/", views.DoctorListView.as_view(), name="doctor-list"),
    path("doctors/add/", views.DoctorCreateView.as_view(), name="doctor-create"),
    path("doctors/<int:pk>/edit/", views.DoctorUpdateView.as_view(), name="doctor-update"),
    path("doctors/<int:pk>/delete/", views.DoctorDeleteView.as_view(), name="doctor-delete"),
    path("schedules/", views.ScheduleListView.as_view(), name="schedule-list"),
    path("schedules/add/", views.ScheduleCreateView.as_view(), name="schedule-create"),
    path("schedules/<int:pk>/edit/", views.ScheduleUpdateView.as_view(), name="schedule-update"),
    path("schedules/<int:pk>/delete/", views.ScheduleDeleteView.as_view(), name="schedule-delete"),
    path("patients/", views.PatientListView.as_view(), name="patient-list"),
    path("patients/add/", views.PatientCreateView.as_view(), name="patient-create"),
    path("patients/<int:pk>/edit/", views.PatientUpdateView.as_view(), name="patient-update"),
    path("patients/<int:pk>/delete/", views.PatientDeleteView.as_view(), name="patient-delete"),
    path("appointments/", views.AppointmentListView.as_view(), name="appointment-list"),
    path("appointments/add/", views.AppointmentCreateView.as_view(), name="appointment-create"),
    path("appointments/book/", views.AppointmentCreateView.as_view(), name="appointment-book"),
    path("appointments/<int:pk>/edit/", views.AppointmentUpdateView.as_view(), name="appointment-update"),
    path("appointments/<int:pk>/cancel/", views.cancel_appointment, name="appointment-cancel"),
    path("appointments/<int:pk>/delete/", views.AppointmentDeleteView.as_view(), name="appointment-delete"),
]
