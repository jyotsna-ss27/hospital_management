from datetime import time, timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .forms import AppointmentForm
from .models import Appointment, Department, Doctor, Patient, Schedule


class HospitalWorkflowTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(username="staff", password="Strong-test-password-2026")
        cls.department = Department.objects.create(name="Cardiology")
        cls.doctor = Doctor.objects.create(
            name="Alex Morgan",
            specialization="Cardiologist",
            department=cls.department,
            phone="555-0123",
            consultation_fee="500.00",
        )
        cls.patient = Patient.objects.create(
            first_name="Jamie",
            last_name="Taylor",
            age=30,
            gender="O",
            phone="555-0456",
        )
        next_monday = timezone.localdate() + timedelta(days=(7 - timezone.localdate().weekday()) % 7 or 7)
        cls.next_monday = next_monday
        cls.schedule = Schedule.objects.create(
            doctor=cls.doctor,
            day_of_week=next_monday.weekday(),
            start_time=time(9, 0),
            end_time=time(12, 0),
        )

    def test_management_pages_require_authentication(self):
        for route in (
            "dashboard",
            "department-list",
            "doctor-list",
            "schedule-list",
            "patient-list",
            "appointment-list",
        ):
            response = self.client.get(reverse(route))
            self.assertEqual(response.status_code, 302)
            self.assertIn(reverse("login"), response.url)

    def test_authenticated_dashboard_and_all_lists_render(self):
        self.client.force_login(self.user)
        for route in (
            "dashboard",
            "department-list",
            "doctor-list",
            "schedule-list",
            "patient-list",
            "appointment-list",
        ):
            with self.subTest(route=route):
                response = self.client.get(reverse(route))
                self.assertEqual(response.status_code, 200)

    def test_appointment_form_rejects_duplicate_doctor_time_slot(self):
        payload = {
            "patient": self.patient.pk,
            "doctor": self.doctor.pk,
            "schedule": self.schedule.pk,
            "appointment_date": self.next_monday.isoformat(),
            "appointment_time": "10:00",
            "reason": "Consultation",
            "status": Appointment.STATUS_SCHEDULED,
        }
        first = AppointmentForm(data=payload)
        self.assertTrue(first.is_valid(), first.errors)
        first.save()

        duplicate = AppointmentForm(data=payload)
        self.assertFalse(duplicate.is_valid())
        self.assertIn("appointment_time", duplicate.errors)

    def test_appointment_date_field_renders_as_native_date_selector(self):
        rendered_field = str(AppointmentForm()["appointment_date"])
        self.assertIn('type="date"', rendered_field)
        self.assertNotIn('type="text"', rendered_field)

    def test_appointment_form_rejects_time_outside_schedule(self):
        form = AppointmentForm(
            data={
                "patient": self.patient.pk,
                "doctor": self.doctor.pk,
                "schedule": self.schedule.pk,
                "appointment_date": self.next_monday.isoformat(),
                "appointment_time": "12:00",
                "reason": "",
                "status": Appointment.STATUS_SCHEDULED,
            }
        )
        self.assertFalse(form.is_valid())
        self.assertIn("appointment_time", form.errors)

    def test_authenticated_user_can_create_searchable_department(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse("department-create"), {"name": "Neurology", "description": "Brain health"})
        self.assertRedirects(response, reverse("department-list"))
        response = self.client.get(reverse("department-list"), {"q": "Neuro"})
        self.assertContains(response, "Neurology")
        self.assertNotContains(response, "Cardiology")
