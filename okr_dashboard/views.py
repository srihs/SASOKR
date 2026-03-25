from django.shortcuts import redirect, get_object_or_404
from django.views.generic import TemplateView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import reverse_lazy
from django.contrib import messages
from django.http import HttpResponseRedirect

from .models import (
    User,
    FiscalYear,
    Cycle,
    Department,
    CompanyOKR,
    DepartmentOKR,
    KeyResult,
    Initiative,
)
from .forms import (
    UserCreateForm,
    UserUpdateForm,
    DepartmentForm,
    DepartmentOKRForm,
    KeyResultForm,
    InitiativeForm,
)


class AdminRequiredMixin(UserPassesTestMixin):
    """Mixin to require admin role for access."""

    def test_func(self):
        return self.request.user.is_authenticated and self.request.user.is_admin

    def handle_no_permission(self):
        messages.error(self.request, 'You must be an admin to perform this action.')
        return redirect('okr_dashboard:kpi_cascade')


class KPICascadeView(LoginRequiredMixin, TemplateView):
    """KPI Cascade view showing hierarchical OKR structure."""

    template_name = 'okr_dashboard/kpi_cascade.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Get filter parameters
        department_id = self.request.GET.get('department', '')
        status_filter = self.request.GET.get('status', '')
        fiscal_year_id = self.request.GET.get('fiscal_year', '')

        # Get active cycle or filter by fiscal year
        if fiscal_year_id:
            cycles = Cycle.objects.filter(fiscal_year_id=fiscal_year_id)
        else:
            cycles = Cycle.objects.filter(is_active=True)

        # Build query for Company OKRs
        company_okrs = CompanyOKR.objects.filter(cycle__in=cycles)

        if status_filter:
            company_okrs = company_okrs.filter(status=status_filter)

        # Prefetch related data for efficiency
        company_okrs = company_okrs.prefetch_related(
            'department_okrs__department',
            'department_okrs__key_results__initiatives',
        )

        # Filter by department if specified
        if department_id:
            company_okrs = company_okrs.filter(
                department_okrs__department_id=department_id
            ).distinct()

        context['company_okrs'] = company_okrs
        context['departments'] = Department.objects.all()
        context['fiscal_years'] = FiscalYear.objects.all()
        context['active_cycle'] = Cycle.objects.filter(is_active=True).first()
        context['cycles'] = Cycle.objects.all()
        context['users'] = User.objects.all()

        # Current filter values for form
        context['selected_department'] = department_id
        context['selected_status'] = status_filter
        context['selected_fiscal_year'] = fiscal_year_id

        return context


class CompanyOKRCreateView(LoginRequiredMixin, AdminRequiredMixin, CreateView):
    """Create a new Company OKR (Admin only)."""

    model = CompanyOKR
    fields = ['cycle', 'title', 'description']
    success_url = reverse_lazy('okr_dashboard:kpi_cascade')

    def form_valid(self, form):
        # Auto-set target_completion_date from cycle's end_date
        form.instance.target_completion_date = form.instance.cycle.end_date
        messages.success(self.request, f'Company OKR "{form.instance.title}" created successfully.')
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request, 'Error creating Company OKR. Please check the form.')
        return HttpResponseRedirect(self.success_url)


class CompanyOKRUpdateView(LoginRequiredMixin, AdminRequiredMixin, UpdateView):
    """Update an existing Company OKR (Admin only)."""

    model = CompanyOKR
    fields = ['cycle', 'title', 'description', 'status']
    success_url = reverse_lazy('okr_dashboard:kpi_cascade')

    def form_valid(self, form):
        # Auto-update target_completion_date if cycle changed
        if 'cycle' in form.changed_data:
            form.instance.target_completion_date = form.instance.cycle.end_date
        messages.success(
            self.request,
            f'Company OKR "{form.instance.title}" updated successfully.'
        )
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(
            self.request,
            'Error updating Company OKR. Please check the form.'
        )
        return HttpResponseRedirect(self.success_url)


class CompanyOKRDeleteView(LoginRequiredMixin, AdminRequiredMixin, DeleteView):
    """Delete a Company OKR (Admin only)."""

    model = CompanyOKR
    success_url = reverse_lazy('okr_dashboard:kpi_cascade')

    def form_valid(self, form):
        messages.success(
            self.request,
            f'Company OKR "{self.object.title}" deleted successfully.'
        )
        return super().form_valid(form)


class FiscalYearListView(LoginRequiredMixin, AdminRequiredMixin, TemplateView):
    """List all fiscal years (Admin only)."""

    template_name = 'okr_dashboard/fiscal_year_list.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['fiscal_years'] = FiscalYear.objects.all()
        return context


class FiscalYearCreateView(LoginRequiredMixin, AdminRequiredMixin, CreateView):
    """Create a new fiscal year (Admin only)."""

    model = FiscalYear
    fields = ['year', 'start_date', 'end_date']
    success_url = reverse_lazy('okr_dashboard:fiscal_year_list')
    template_name = 'okr_dashboard/fiscal_year_form.html'

    def form_valid(self, form):
        messages.success(
            self.request,
            f'Fiscal Year "{form.instance}" created successfully.'
        )
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(
            self.request,
            'Error creating fiscal year. Please check the form.'
        )
        return super().form_invalid(form)


class FiscalYearUpdateView(LoginRequiredMixin, AdminRequiredMixin, UpdateView):
    """Update an existing fiscal year (Admin only)."""

    model = FiscalYear
    fields = ['year', 'start_date', 'end_date']
    success_url = reverse_lazy('okr_dashboard:fiscal_year_list')
    template_name = 'okr_dashboard/fiscal_year_form.html'

    def form_valid(self, form):
        messages.success(
            self.request,
            f'Fiscal Year "{form.instance}" updated successfully.'
        )
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(
            self.request,
            'Error updating fiscal year. Please check the form.'
        )
        return super().form_invalid(form)


class FiscalYearDeleteView(LoginRequiredMixin, AdminRequiredMixin, DeleteView):
    """Delete a fiscal year (Admin only)."""

    model = FiscalYear
    success_url = reverse_lazy('okr_dashboard:fiscal_year_list')
    template_name = 'okr_dashboard/fiscal_year_confirm_delete.html'

    def form_valid(self, form):
        messages.success(
            self.request,
            f'Fiscal Year "{self.object}" deleted successfully.'
        )
        return super().form_valid(form)


class CycleListView(LoginRequiredMixin, AdminRequiredMixin, TemplateView):
    """List all cycles (Admin only)."""

    template_name = 'okr_dashboard/cycle_list.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['cycles'] = Cycle.objects.all().select_related('fiscal_year')
        context['fiscal_years'] = FiscalYear.objects.all()
        return context


class CycleCreateView(LoginRequiredMixin, AdminRequiredMixin, CreateView):
    """Create a new cycle (Admin only)."""

    model = Cycle
    fields = ['fiscal_year', 'name', 'start_date', 'end_date', 'is_active']
    success_url = reverse_lazy('okr_dashboard:cycle_list')
    template_name = 'okr_dashboard/cycle_form.html'

    def form_valid(self, form):
        # If this cycle is being set as active, deactivate all others
        if form.instance.is_active:
            Cycle.objects.filter(is_active=True).update(is_active=False)
        messages.success(
            self.request,
            f'Cycle "{form.instance.name}" created successfully.'
        )
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(
            self.request,
            'Error creating cycle. Please check the form.'
        )
        return super().form_invalid(form)


class CycleUpdateView(LoginRequiredMixin, AdminRequiredMixin, UpdateView):
    """Update an existing cycle (Admin only)."""

    model = Cycle
    fields = ['fiscal_year', 'name', 'start_date', 'end_date', 'is_active']
    success_url = reverse_lazy('okr_dashboard:cycle_list')
    template_name = 'okr_dashboard/cycle_form.html'

    def form_valid(self, form):
        # If this cycle is being set as active, deactivate all others
        if form.instance.is_active:
            Cycle.objects.exclude(pk=form.instance.pk).filter(
                is_active=True
            ).update(is_active=False)
        messages.success(
            self.request,
            f'Cycle "{form.instance.name}" updated successfully.'
        )
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(
            self.request,
            'Error updating cycle. Please check the form.'
        )
        return super().form_invalid(form)


class CycleDeleteView(LoginRequiredMixin, AdminRequiredMixin, DeleteView):
    """Delete a cycle (Admin only)."""

    model = Cycle
    success_url = reverse_lazy('okr_dashboard:cycle_list')
    template_name = 'okr_dashboard/cycle_confirm_delete.html'

    def form_valid(self, form):
        messages.success(
            self.request,
            f'Cycle "{self.object.name}" deleted successfully.'
        )
        return super().form_valid(form)


class CompanyOKRListView(LoginRequiredMixin, AdminRequiredMixin, TemplateView):
    """List all company OKRs (Admin only)."""

    template_name = 'okr_dashboard/company_okr_list.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['company_okrs'] = CompanyOKR.objects.all().select_related(
            'cycle', 'cycle__fiscal_year'
        )
        context['cycles'] = Cycle.objects.all()
        return context


def home_redirect(request):
    """Redirect home to KPI Cascade."""
    return redirect('okr_dashboard:kpi_cascade')


# ---------------------------------------------------------------------------
# User Management Views (Admin only)
# ---------------------------------------------------------------------------


class UserListView(LoginRequiredMixin, AdminRequiredMixin, TemplateView):
    """List all users (Admin only)."""

    template_name = 'okr_dashboard/user_list.html'

    def get_context_data(self, **kwargs):
        """Return all users with their related departments."""
        context = super().get_context_data(**kwargs)
        context['users'] = User.objects.all().order_by('username')
        return context


class UserCreateView(LoginRequiredMixin, AdminRequiredMixin, CreateView):
    """Create a new user (Admin only)."""

    model = User
    form_class = UserCreateForm
    success_url = reverse_lazy('okr_dashboard:user_list')
    template_name = 'okr_dashboard/user_form.html'

    def form_valid(self, form):
        """Display a success message after user creation."""
        messages.success(
            self.request,
            f'User "{form.instance.username}" created successfully.'
        )
        return super().form_valid(form)

    def form_invalid(self, form):
        """Display an error message when form validation fails."""
        messages.error(
            self.request,
            'Error creating user. Please check the form.'
        )
        return super().form_invalid(form)


class UserUpdateView(LoginRequiredMixin, AdminRequiredMixin, UpdateView):
    """Update an existing user (Admin only)."""

    model = User
    form_class = UserUpdateForm
    success_url = reverse_lazy('okr_dashboard:user_list')
    template_name = 'okr_dashboard/user_form.html'

    def form_valid(self, form):
        """Display a success message after user update."""
        messages.success(
            self.request,
            f'User "{form.instance.username}" updated successfully.'
        )
        return super().form_valid(form)

    def form_invalid(self, form):
        """Display an error message when form validation fails."""
        messages.error(
            self.request,
            'Error updating user. Please check the form.'
        )
        return super().form_invalid(form)


class UserDeleteView(LoginRequiredMixin, AdminRequiredMixin, DeleteView):
    """Delete a user (Admin only)."""

    model = User
    success_url = reverse_lazy('okr_dashboard:user_list')
    template_name = 'okr_dashboard/user_confirm_delete.html'

    def form_valid(self, form):
        """Display a success message after user deletion."""
        messages.success(
            self.request,
            f'User "{self.object.username}" deleted successfully.'
        )
        return super().form_valid(form)


# ---------------------------------------------------------------------------
# Department Management Views (Admin only)
# ---------------------------------------------------------------------------


class DepartmentListView(LoginRequiredMixin, AdminRequiredMixin, TemplateView):
    """List all departments (Admin only)."""

    template_name = 'okr_dashboard/department_list.html'

    def get_context_data(self, **kwargs):
        """Return all departments with their lead users."""
        context = super().get_context_data(**kwargs)
        context['departments'] = Department.objects.all().select_related('lead')
        return context


class DepartmentCreateView(LoginRequiredMixin, AdminRequiredMixin, CreateView):
    """Create a new department (Admin only)."""

    model = Department
    form_class = DepartmentForm
    success_url = reverse_lazy('okr_dashboard:department_list')
    template_name = 'okr_dashboard/department_form.html'

    def form_valid(self, form):
        """Display a success message after department creation."""
        messages.success(
            self.request,
            f'Department "{form.instance.name}" created successfully.'
        )
        return super().form_valid(form)

    def form_invalid(self, form):
        """Display an error message when form validation fails."""
        messages.error(
            self.request,
            'Error creating department. Please check the form.'
        )
        return super().form_invalid(form)


class DepartmentUpdateView(LoginRequiredMixin, AdminRequiredMixin, UpdateView):
    """Update an existing department (Admin only)."""

    model = Department
    form_class = DepartmentForm
    success_url = reverse_lazy('okr_dashboard:department_list')
    template_name = 'okr_dashboard/department_form.html'

    def form_valid(self, form):
        """Display a success message after department update."""
        messages.success(
            self.request,
            f'Department "{form.instance.name}" updated successfully.'
        )
        return super().form_valid(form)

    def form_invalid(self, form):
        """Display an error message when form validation fails."""
        messages.error(
            self.request,
            'Error updating department. Please check the form.'
        )
        return super().form_invalid(form)


class DepartmentDeleteView(LoginRequiredMixin, AdminRequiredMixin, DeleteView):
    """Delete a department (Admin only)."""

    model = Department
    success_url = reverse_lazy('okr_dashboard:department_list')
    template_name = 'okr_dashboard/department_confirm_delete.html'

    def form_valid(self, form):
        """Display a success message after department deletion."""
        messages.success(
            self.request,
            f'Department "{self.object.name}" deleted successfully.'
        )
        return super().form_valid(form)


# ---------------------------------------------------------------------------
# Department OKR Management Views (Admin only)
# ---------------------------------------------------------------------------


class DepartmentOKRListView(LoginRequiredMixin, AdminRequiredMixin, TemplateView):
    """List all department OKRs (Admin only)."""

    template_name = 'okr_dashboard/department_okr_list.html'

    def get_context_data(self, **kwargs):
        """Return all department OKRs with related company OKRs, departments, and owners."""
        context = super().get_context_data(**kwargs)
        context['department_okrs'] = DepartmentOKR.objects.all().select_related(
            'company_okr', 'department', 'owner'
        )
        return context


class DepartmentOKRCreateView(LoginRequiredMixin, AdminRequiredMixin, CreateView):
    """Create a new Department OKR (Admin only)."""

    model = DepartmentOKR
    form_class = DepartmentOKRForm
    success_url = reverse_lazy('okr_dashboard:department_okr_list')
    template_name = 'okr_dashboard/department_okr_form.html'

    def form_valid(self, form):
        """Display a success message after Department OKR creation."""
        messages.success(
            self.request,
            f'Department OKR "{form.instance.title}" created successfully.'
        )
        return super().form_valid(form)

    def form_invalid(self, form):
        """Display an error message when form validation fails."""
        messages.error(
            self.request,
            'Error creating Department OKR. Please check the form.'
        )
        return super().form_invalid(form)


class DepartmentOKRUpdateView(LoginRequiredMixin, AdminRequiredMixin, UpdateView):
    """Update an existing Department OKR (Admin only)."""

    model = DepartmentOKR
    form_class = DepartmentOKRForm
    success_url = reverse_lazy('okr_dashboard:department_okr_list')
    template_name = 'okr_dashboard/department_okr_form.html'

    def form_valid(self, form):
        """Display a success message after Department OKR update."""
        messages.success(
            self.request,
            f'Department OKR "{form.instance.title}" updated successfully.'
        )
        return super().form_valid(form)

    def form_invalid(self, form):
        """Display an error message when form validation fails."""
        messages.error(
            self.request,
            'Error updating Department OKR. Please check the form.'
        )
        return super().form_invalid(form)


class DepartmentOKRDeleteView(LoginRequiredMixin, AdminRequiredMixin, DeleteView):
    """Delete a Department OKR (Admin only)."""

    model = DepartmentOKR
    success_url = reverse_lazy('okr_dashboard:department_okr_list')
    template_name = 'okr_dashboard/department_okr_confirm_delete.html'

    def form_valid(self, form):
        """Display a success message after Department OKR deletion."""
        messages.success(
            self.request,
            f'Department OKR "{self.object.title}" deleted successfully.'
        )
        return super().form_valid(form)


# ---------------------------------------------------------------------------
# Key Result Management Views (Admin only)
# ---------------------------------------------------------------------------


class KeyResultListView(LoginRequiredMixin, AdminRequiredMixin, TemplateView):
    """List all key results (Admin only)."""

    template_name = 'okr_dashboard/key_result_list.html'

    def get_context_data(self, **kwargs):
        """Return all key results with their related department OKRs and owners."""
        context = super().get_context_data(**kwargs)
        context['key_results'] = KeyResult.objects.all().select_related(
            'department_okr', 'department_okr__department', 'owner'
        )
        return context


class KeyResultCreateView(LoginRequiredMixin, AdminRequiredMixin, CreateView):
    """Create a new key result (Admin only)."""

    model = KeyResult
    form_class = KeyResultForm
    success_url = reverse_lazy('okr_dashboard:key_result_list')
    template_name = 'okr_dashboard/key_result_form.html'

    def form_valid(self, form):
        """Display a success message after key result creation."""
        messages.success(
            self.request,
            f'Key Result "{form.instance.title}" created successfully.'
        )
        return super().form_valid(form)

    def form_invalid(self, form):
        """Display an error message when form validation fails."""
        messages.error(
            self.request,
            'Error creating key result. Please check the form.'
        )
        return super().form_invalid(form)


class KeyResultUpdateView(LoginRequiredMixin, AdminRequiredMixin, UpdateView):
    """Update an existing key result (Admin only)."""

    model = KeyResult
    form_class = KeyResultForm
    success_url = reverse_lazy('okr_dashboard:key_result_list')
    template_name = 'okr_dashboard/key_result_form.html'

    def form_valid(self, form):
        """Display a success message after key result update."""
        messages.success(
            self.request,
            f'Key Result "{form.instance.title}" updated successfully.'
        )
        return super().form_valid(form)

    def form_invalid(self, form):
        """Display an error message when form validation fails."""
        messages.error(
            self.request,
            'Error updating key result. Please check the form.'
        )
        return super().form_invalid(form)


class KeyResultDeleteView(LoginRequiredMixin, AdminRequiredMixin, DeleteView):
    """Delete a key result (Admin only)."""

    model = KeyResult
    success_url = reverse_lazy('okr_dashboard:key_result_list')
    template_name = 'okr_dashboard/key_result_confirm_delete.html'

    def form_valid(self, form):
        """Display a success message after key result deletion."""
        messages.success(
            self.request,
            f'Key Result "{self.object.title}" deleted successfully.'
        )
        return super().form_valid(form)


# ---------------------------------------------------------------------------
# Initiative Management Views (Admin only)
# ---------------------------------------------------------------------------


class InitiativeListView(LoginRequiredMixin, AdminRequiredMixin, TemplateView):
    """List all initiatives (Admin only)."""

    template_name = 'okr_dashboard/initiative_list.html'

    def get_context_data(self, **kwargs):
        """Return all initiatives with their related key results and owners."""
        context = super().get_context_data(**kwargs)
        context['initiatives'] = Initiative.objects.all().select_related(
            'key_result', 'owner'
        )
        return context


class InitiativeCreateView(LoginRequiredMixin, AdminRequiredMixin, CreateView):
    """Create a new initiative (Admin only)."""

    model = Initiative
    form_class = InitiativeForm
    success_url = reverse_lazy('okr_dashboard:initiative_list')
    template_name = 'okr_dashboard/initiative_form.html'

    def form_valid(self, form):
        """Display a success message after initiative creation."""
        messages.success(
            self.request,
            f'Initiative "{form.instance.title}" created successfully.'
        )
        return super().form_valid(form)

    def form_invalid(self, form):
        """Display an error message when form validation fails."""
        messages.error(
            self.request,
            'Error creating initiative. Please check the form.'
        )
        return super().form_invalid(form)


class InitiativeUpdateView(LoginRequiredMixin, AdminRequiredMixin, UpdateView):
    """Update an existing initiative (Admin only)."""

    model = Initiative
    form_class = InitiativeForm
    success_url = reverse_lazy('okr_dashboard:initiative_list')
    template_name = 'okr_dashboard/initiative_form.html'

    def form_valid(self, form):
        """Display a success message after initiative update."""
        messages.success(
            self.request,
            f'Initiative "{form.instance.title}" updated successfully.'
        )
        return super().form_valid(form)

    def form_invalid(self, form):
        """Display an error message when form validation fails."""
        messages.error(
            self.request,
            'Error updating initiative. Please check the form.'
        )
        return super().form_invalid(form)


class InitiativeDeleteView(LoginRequiredMixin, AdminRequiredMixin, DeleteView):
    """Delete an initiative (Admin only)."""

    model = Initiative
    success_url = reverse_lazy('okr_dashboard:initiative_list')
    template_name = 'okr_dashboard/initiative_confirm_delete.html'

    def form_valid(self, form):
        """Display a success message after initiative deletion."""
        messages.success(
            self.request,
            f'Initiative "{self.object.title}" deleted successfully.'
        )
        return super().form_valid(form)
