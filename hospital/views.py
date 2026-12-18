from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import IntegrityError, transaction
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect
from django.views.decorators.http import require_POST
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import CreateView, DeleteView, ListView, TemplateView, UpdateView

from .forms import AppointmentForm, DepartmentForm, DoctorForm, PatientForm, ScheduleForm
from .models import Appointment, Department, Doctor, Patient, Schedule


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = "dashboard.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        today = timezone.localdate()
        context.update(
            department_count=Department.objects.count(),
            doctor_count=Doctor.objects.count(),
            patient_count=Patient.objects.count(),
            appointment_count=Appointment.objects.count(),
            today_count=Appointment.objects.filter(appointment_date=today).exclude(
                status=Appointment.STATUS_CANCELLED
            ).count(),
            scheduled_count=Appointment.objects.filter(status=Appointment.STATUS_SCHEDULED).count(),
            completed_count=Appointment.objects.filter(status=Appointment.STATUS_COMPLETED).count(),
            cancelled_count=Appointment.objects.filter(status=Appointment.STATUS_CANCELLED).count(),
            upcoming=Appointment.objects.filter(appointment_date__gte=today)
            .exclude(status=Appointment.STATUS_CANCELLED)
            .select_related("patient", "doctor", "schedule")[:6],
        )
        return context


class SearchableListView(LoginRequiredMixin, ListView):
    search_fields = ()
    paginate_by = 10

    def get_queryset(self):
        queryset = super().get_queryset()
        query = self.request.GET.get("q", "").strip()
        if query:
            lookup = Q()
            for field in self.search_fields:
                lookup |= Q(**{f"{field}__icontains": query})
            queryset = queryset.filter(lookup)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["search_query"] = self.request.GET.get("q", "").strip()
        return context


class CrudCreateView(LoginRequiredMixin, CreateView):
    success_message = "Record created successfully."

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, self.success_message)
        return response


class CrudUpdateView(LoginRequiredMixin, UpdateView):
    success_message = "Record updated successfully."

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, self.success_message)
        return response


class CrudDeleteView(LoginRequiredMixin, DeleteView):
    success_message = "Record deleted successfully."

    def form_valid(self, form):
        try:
            response = super().form_valid(form)
            messages.success(self.request, self.success_message)
            return response
        except IntegrityError:
            messages.error(self.request, "This record is in use and cannot be deleted.")
            return self.get(self.request, *self.args, **self.kwargs)


class DepartmentListView(SearchableListView):
    model = Department
    template_name = "crud/list.html"
    context_object_name = "items"
    search_fields = ("name", "description")
    page_title = "Departments"
    create_url_name = "department-create"
    columns = [("name", "Department"), ("description", "Description")]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(page_title=self.page_title, create_url_name=self.create_url_name, columns=self.columns)
        return context


class DoctorListView(DepartmentListView):
    model = Doctor
    search_fields = ("name", "specialization", "department__name", "phone")
    page_title = "Doctors"
    create_url_name = "doctor-create"
    columns = [("name", "Doctor"), ("specialization", "Specialization"), ("department", "Department"), ("phone", "Phone"), ("consultation_fee", "Consultation fee")]


class ScheduleListView(DepartmentListView):
    model = Schedule
    search_fields = ("doctor__name",)
    page_title = "Schedules"
    create_url_name = "schedule-create"
    columns = [
        ("doctor", "Doctor"),
        ("get_day_of_week_display", "Day"),
        ("start_time", "Starts"),
        ("end_time", "Ends"),
        ("is_active", "Active"),
    ]


class PatientListView(DepartmentListView):
    model = Patient
    search_fields = ("first_name", "last_name", "phone", "email")
    page_title = "Patients"
    create_url_name = "patient-create"
    columns = [
        ("full_name", "Patient"),
        ("phone", "Phone"),
        ("email", "Email"),
        ("age", "Age"),
    ]


class AppointmentListView(DepartmentListView):
    model = Appointment
    search_fields = ("patient__first_name", "patient__last_name", "doctor__name", "status")
    page_title = "Appointments"
    create_url_name = "appointment-create"
    columns = [
        ("patient", "Patient"),
        ("doctor", "Doctor"),
        ("appointment_date", "Date"),
        ("appointment_time", "Time"),
        ("status", "Status"),
    ]

    def get_queryset(self):
        return super().get_queryset().select_related("patient", "doctor", "schedule")


class DepartmentCreateView(CrudCreateView):
    model = Department
    form_class = DepartmentForm
    template_name = "crud/form.html"
    success_url = reverse_lazy("department-list")
    page_title = "Add department"


class DepartmentUpdateView(CrudUpdateView):
    model = Department
    form_class = DepartmentForm
    template_name = "crud/form.html"
    success_url = reverse_lazy("department-list")
    page_title = "Edit department"


class DepartmentDeleteView(CrudDeleteView):
    model = Department
    template_name = "crud/confirm_delete.html"
    success_url = reverse_lazy("department-list")
    page_title = "Delete department"


class DoctorCreateView(CrudCreateView):
    model = Doctor
    form_class = DoctorForm
    template_name = "crud/form.html"
    success_url = reverse_lazy("doctor-list")
    page_title = "Add doctor"


class DoctorUpdateView(CrudUpdateView):
    model = Doctor
    form_class = DoctorForm
    template_name = "crud/form.html"
    success_url = reverse_lazy("doctor-list")
    page_title = "Edit doctor"


class DoctorDeleteView(CrudDeleteView):
    model = Doctor
    template_name = "crud/confirm_delete.html"
    success_url = reverse_lazy("doctor-list")
    page_title = "Delete doctor"


class ScheduleCreateView(CrudCreateView):
    model = Schedule
    form_class = ScheduleForm
    template_name = "crud/form.html"
    success_url = reverse_lazy("schedule-list")
    page_title = "Add schedule"


class ScheduleUpdateView(CrudUpdateView):
    model = Schedule
    form_class = ScheduleForm
    template_name = "crud/form.html"
    success_url = reverse_lazy("schedule-list")
    page_title = "Edit schedule"


class ScheduleDeleteView(CrudDeleteView):
    model = Schedule
    template_name = "crud/confirm_delete.html"
    success_url = reverse_lazy("schedule-list")
    page_title = "Delete schedule"


class PatientCreateView(CrudCreateView):
    model = Patient
    form_class = PatientForm
    template_name = "crud/form.html"
    success_url = reverse_lazy("patient-list")
    page_title = "Add patient"


class PatientUpdateView(CrudUpdateView):
    model = Patient
    form_class = PatientForm
    template_name = "crud/form.html"
    success_url = reverse_lazy("patient-list")
    page_title = "Edit patient"


class PatientDeleteView(CrudDeleteView):
    model = Patient
    template_name = "crud/confirm_delete.html"
    success_url = reverse_lazy("patient-list")
    page_title = "Delete patient"


class AppointmentCreateView(CrudCreateView):
    model = Appointment
    form_class = AppointmentForm
    template_name = "crud/form.html"
    success_url = reverse_lazy("appointment-list")
    page_title = "Book appointment"
    success_message = "Appointment booked successfully."

    def form_valid(self, form):
        try:
            with transaction.atomic():
                return super().form_valid(form)
        except IntegrityError:
            form.add_error("appointment_time", "This doctor already has an appointment at that time.")
            return self.form_invalid(form)


class AppointmentUpdateView(CrudUpdateView):
    model = Appointment
    form_class = AppointmentForm
    template_name = "crud/form.html"
    success_url = reverse_lazy("appointment-list")
    page_title = "Edit appointment"

    def form_valid(self, form):
        try:
            with transaction.atomic():
                return super().form_valid(form)
        except IntegrityError:
            form.add_error("appointment_time", "This doctor already has an appointment at that time.")
            return self.form_invalid(form)


class AppointmentDeleteView(CrudDeleteView):
    model = Appointment
    template_name = "crud/confirm_delete.html"
    success_url = reverse_lazy("appointment-list")
    page_title = "Delete appointment"


@require_POST
def cancel_appointment(request, pk):
    if not request.user.is_authenticated:
        return redirect("login")
    appointment = get_object_or_404(Appointment, pk=pk)
    appointment.status = Appointment.STATUS_CANCELLED
    appointment.save(update_fields=["status"])
    messages.success(request, "Appointment cancelled successfully.")
    return redirect("appointment-list")
