from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q
from datetime import datetime
from django.utils import timezone


class Department(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Doctor(models.Model):
    name = models.CharField(max_length=120)
    specialization = models.CharField(max_length=120)
    department = models.ForeignKey(Department, on_delete=models.PROTECT, related_name="doctors")
    phone = models.CharField(max_length=20)
    email = models.EmailField(blank=True, null=True, unique=True)
    consultation_fee = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"Dr. {self.name}"


class Schedule(models.Model):
    DAYS = [
        (0, "Monday"),
        (1, "Tuesday"),
        (2, "Wednesday"),
        (3, "Thursday"),
        (4, "Friday"),
        (5, "Saturday"),
        (6, "Sunday"),
    ]
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name="schedules")
    day_of_week = models.PositiveSmallIntegerField(choices=DAYS)
    start_time = models.TimeField()
    end_time = models.TimeField()
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["doctor__name", "day_of_week", "start_time"]
        constraints = [
            models.UniqueConstraint(
                fields=["doctor", "day_of_week", "start_time"],
                name="unique_doctor_schedule_start",
            ),
            models.CheckConstraint(
                condition=Q(end_time__gt=models.F("start_time")),
                name="schedule_end_after_start",
            ),
        ]

    def clean(self):
        if self.start_time and self.end_time and self.start_time >= self.end_time:
            raise ValidationError({"end_time": "End time must be later than start time."})

    def __str__(self):
        return f"{self.doctor} · {self.get_day_of_week_display()} {self.start_time:%H:%M}–{self.end_time:%H:%M}"


class Patient(models.Model):
    GENDERS = [("F", "Female"), ("M", "Male"), ("O", "Other")]
    first_name = models.CharField(max_length=80)
    last_name = models.CharField(max_length=80)
    age = models.PositiveSmallIntegerField()
    gender = models.CharField(max_length=1, choices=GENDERS)
    phone = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["last_name", "first_name"]

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    def clean(self):
        if self.age is not None and not 0 < self.age <= 150:
            raise ValidationError({"age": "Age must be between 1 and 150."})

    def __str__(self):
        return self.full_name


class Appointment(models.Model):
    STATUS_SCHEDULED = "scheduled"
    STATUS_COMPLETED = "completed"
    STATUS_CANCELLED = "cancelled"
    STATUSES = [
        (STATUS_SCHEDULED, "Scheduled"),
        (STATUS_COMPLETED, "Completed"),
        (STATUS_CANCELLED, "Cancelled"),
    ]
    patient = models.ForeignKey(Patient, on_delete=models.PROTECT, related_name="appointments")
    doctor = models.ForeignKey(Doctor, on_delete=models.PROTECT, related_name="appointments")
    schedule = models.ForeignKey(Schedule, on_delete=models.PROTECT, related_name="appointments")
    appointment_date = models.DateField()
    appointment_time = models.TimeField()
    reason = models.TextField(blank=True)
    status = models.CharField(max_length=12, choices=STATUSES, default=STATUS_SCHEDULED)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["appointment_date", "appointment_time"]
        constraints = [
            models.UniqueConstraint(
                fields=["doctor", "appointment_date", "appointment_time"],
                name="unique_doctor_appointment_slot",
            ),
        ]

    def clean(self):
        errors = {}
        if self.appointment_date and self.appointment_time:
            appointment_at = timezone.make_aware(
                datetime.combine(self.appointment_date, self.appointment_time)
            )
            if appointment_at <= timezone.now():
                errors["appointment_date"] = "Appointments must be booked for a future date and time."
        if self.schedule_id and self.doctor_id:
            if self.schedule.doctor_id != self.doctor_id:
                errors["schedule"] = "Choose a schedule belonging to the selected doctor."
            elif self.appointment_date and self.appointment_time:
                if self.schedule.day_of_week != self.appointment_date.weekday():
                    errors["appointment_date"] = "The selected schedule is not available on this weekday."
                elif not (self.schedule.start_time <= self.appointment_time < self.schedule.end_time):
                    errors["appointment_time"] = "Choose a time within the doctor's scheduled hours."
                elif not self.schedule.is_active:
                    errors["schedule"] = "This schedule is currently inactive."
        if self.doctor_id and self.appointment_date and self.appointment_time:
            existing = Appointment.objects.filter(
                doctor_id=self.doctor_id,
                appointment_date=self.appointment_date,
                appointment_time=self.appointment_time,
            )
            if self.pk:
                existing = existing.exclude(pk=self.pk)
            if existing.exists():
                errors["appointment_time"] = "This doctor already has an appointment at that time."
        if errors:
            raise ValidationError(errors)

    def __str__(self):
        return f"{self.patient} with {self.doctor} on {self.appointment_date:%b %d, %Y}"
