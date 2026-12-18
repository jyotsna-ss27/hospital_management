from django import forms
from django.utils import timezone

from .models import Appointment, Department, Doctor, Patient, Schedule


class StyledModelForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs["class"] = "form-check-input"
            else:
                field.widget.attrs["class"] = "form-control"
                if isinstance(field.widget, forms.DateInput):
                    field.widget.input_type = "date"
                elif isinstance(field.widget, forms.TimeInput):
                    field.widget.input_type = "time"


class DepartmentForm(StyledModelForm):
    class Meta:
        model = Department
        fields = ["name", "description"]
        widgets = {"description": forms.Textarea(attrs={"rows": 3})}


class DoctorForm(StyledModelForm):
    class Meta:
        model = Doctor
        fields = ["name", "specialization", "department", "phone", "email", "consultation_fee"]


class ScheduleForm(StyledModelForm):
    class Meta:
        model = Schedule
        fields = ["doctor", "day_of_week", "start_time", "end_time", "is_active"]


class PatientForm(StyledModelForm):
    class Meta:
        model = Patient
        fields = ["first_name", "last_name", "age", "gender", "phone", "email", "address"]
        widgets = {
            "address": forms.Textarea(attrs={"rows": 3}),
        }


class AppointmentForm(StyledModelForm):
    class Meta:
        model = Appointment
        fields = [
            "patient",
            "doctor",
            "schedule",
            "appointment_date",
            "appointment_time",
            "reason",
            "status",
        ]
        widgets = {
            "appointment_date": forms.DateInput(),
            "appointment_time": forms.TimeInput(),
            "reason": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["schedule"].queryset = Schedule.objects.filter(is_active=True).select_related("doctor")

    def clean_appointment_date(self):
        date = self.cleaned_data["appointment_date"]
        if date < timezone.localdate():
            raise forms.ValidationError("Appointments cannot be booked in the past.")
        return date
