from django.contrib import admin

from .models import Appointment, Department, Doctor, Patient, Schedule


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ("name", "created_at")
    search_fields = ("name",)


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ("name", "specialization", "department", "phone", "consultation_fee")
    list_filter = ("department",)
    search_fields = ("name", "specialization", "email")


@admin.register(Schedule)
class ScheduleAdmin(admin.ModelAdmin):
    list_display = ("doctor", "day_of_week", "start_time", "end_time", "is_active")
    list_filter = ("day_of_week", "is_active")


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ("first_name", "last_name", "age", "phone", "email", "created_at")
    search_fields = ("first_name", "last_name", "phone", "email")


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ("patient", "doctor", "appointment_date", "appointment_time", "status")
    list_filter = ("status", "appointment_date", "doctor")
    search_fields = ("patient__first_name", "patient__last_name", "doctor__name")
