import logging
from datetime import date
from decimal import Decimal, InvalidOperation

from django.db import transaction
from django.shortcuts import redirect, get_object_or_404
from django.views import View
from django.views.generic import TemplateView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.decorators import login_required
from django.urls import reverse, reverse_lazy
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
    WizardDepartmentOKRForm,
    WizardKeyResultFormSet,
    WizardInitiativeFormSet,
)

logger = logging.getLogger(__name__)


class AdminRequiredMixin(UserPassesTestMixin):
    """Mixin to require admin role for access."""

    def test_func(self):
        """Return True only if the authenticated user has the admin role."""
        return self.request.user.is_authenticated and self.request.user.is_admin

    def handle_no_permission(self):
        """Redirect non-admin users to the KPI Cascade with an error message."""
        messages.error(self.request, 'You must be an admin to perform this action.')
        return redirect('okr_dashboard:kpi_cascade')


class DepartmentAccessMixin(UserPassesTestMixin):
    """Mixin that grants access to admin users and department heads.

    Admin users have full access to all resources. Department head users
    are granted access only to resources that belong to their assigned
    department (determined via Department.lead FK).

    For list views, subclasses should override ``get_context_data`` and
    use ``get_user_department()`` to filter querysets appropriately.

    For detail/update/delete views operating on a single object, this
    mixin verifies that the object belongs to the department head's
    department by calling ``get_object_department()``.
    """

    def test_func(self):
        """Allow access for admins and department heads with a valid department."""
        user = self.request.user
        if not user.is_authenticated:
            return False
        if user.is_admin:
            return True
        if user.is_department_head:
            department = user.department
            if department is None:
                logger.warning(
                    'Department head "%s" has no assigned department.',
                    user.username,
                )
                return False
            # For single-object views, verify the object belongs to this department
            obj_department = self.get_object_department()
            if obj_department is not None:
                return obj_department == department
            return True
        return False

    def handle_no_permission(self):
        """Redirect unauthorised users to the KPI Cascade with an error message."""
        messages.error(
            self.request,
            'You do not have permission to access this resource.'
        )
        return redirect('okr_dashboard:kpi_cascade')

    def get_object_department(self):
        """Return the department associated with the current object, or None.

        Subclasses that operate on a single object (update, delete) should
        override this method to extract the department from the object.
        List and create views return None (no single-object check needed).

        Returns:
            Department instance or None.
        """
        return None

    def get_user_department(self):
        """Return the department for the current user, or None for admins.

        Returns:
            Department instance for department heads, None for admins.
        """
        user = self.request.user
        if user.is_admin:
            return None
        return user.department


class KPICascadeView(LoginRequiredMixin, TemplateView):
    """KPI Cascade view showing hierarchical OKR structure."""

    template_name = 'okr_dashboard/kpi_cascade.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Get filter parameters
        department_id = self.request.GET.get('department', '')
        status_filter = self.request.GET.get('status', '')
        fiscal_year_id = self.request.GET.get('fiscal_year', '')

        # Build query for Company OKRs, filtered by fiscal year
        if fiscal_year_id:
            company_okrs = CompanyOKR.objects.filter(
                fiscal_year_id=fiscal_year_id
            )
        else:
            company_okrs = CompanyOKR.objects.all()

        if status_filter:
            company_okrs = company_okrs.filter(status=status_filter)

        # Prefetch related data for efficiency
        company_okrs = company_okrs.select_related(
            'fiscal_year',
        ).prefetch_related(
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
        context['users'] = User.objects.all()

        # Current filter values for form
        context['selected_department'] = department_id
        context['selected_status'] = status_filter
        context['selected_fiscal_year'] = fiscal_year_id

        return context


class CompanyOKRCreateView(LoginRequiredMixin, AdminRequiredMixin, CreateView):
    """Create a new Company OKR (Admin only)."""

    model = CompanyOKR
    fields = ['fiscal_year', 'title', 'description']
    success_url = reverse_lazy('okr_dashboard:kpi_cascade')

    def form_valid(self, form):
        """Set target completion date from fiscal year end date and save."""
        form.instance.target_completion_date = form.instance.fiscal_year.end_date
        messages.success(self.request, f'Company OKR "{form.instance.title}" created successfully.')
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request, 'Error creating Company OKR. Please check the form.')
        return HttpResponseRedirect(self.success_url)


class CompanyOKRUpdateView(LoginRequiredMixin, AdminRequiredMixin, UpdateView):
    """Update an existing Company OKR (Admin only)."""

    model = CompanyOKR
    fields = ['fiscal_year', 'title', 'description', 'status']
    success_url = reverse_lazy('okr_dashboard:kpi_cascade')

    def form_valid(self, form):
        """Update target completion date if fiscal year changed and save."""
        if 'fiscal_year' in form.changed_data:
            form.instance.target_completion_date = form.instance.fiscal_year.end_date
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
            'fiscal_year'
        )
        context['fiscal_years'] = FiscalYear.objects.all()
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


class DepartmentOKRListView(LoginRequiredMixin, DepartmentAccessMixin, TemplateView):
    """List department OKRs.

    Admins see all department OKRs. Department heads see only OKRs
    belonging to their assigned department.
    """

    template_name = 'okr_dashboard/department_okr_list.html'

    def get_context_data(self, **kwargs):
        """Return department OKRs filtered by the user's department scope."""
        context = super().get_context_data(**kwargs)
        queryset = DepartmentOKR.objects.all().select_related(
            'company_okr', 'department', 'owner'
        )
        department = self.get_user_department()
        if department is not None:
            queryset = queryset.filter(department=department)
        context['department_okrs'] = queryset
        return context


class DepartmentOKRCreateView(LoginRequiredMixin, DepartmentAccessMixin, CreateView):
    """Create a new Department OKR.

    Admins can create for any department. Department heads can only
    create OKRs for their own department.
    """

    model = DepartmentOKR
    form_class = DepartmentOKRForm
    success_url = reverse_lazy('okr_dashboard:department_okr_list')
    template_name = 'okr_dashboard/department_okr_form.html'

    def get_form_kwargs(self):
        """Pass the current user to the form for department scoping."""
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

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


class DepartmentOKRUpdateView(LoginRequiredMixin, DepartmentAccessMixin, UpdateView):
    """Update an existing Department OKR.

    Admins can edit any Department OKR. Department heads can only edit
    OKRs belonging to their assigned department.
    """

    model = DepartmentOKR
    form_class = DepartmentOKRForm
    success_url = reverse_lazy('okr_dashboard:department_okr_list')
    template_name = 'okr_dashboard/department_okr_form.html'

    def get_object_department(self):
        """Return the department of the Department OKR being edited."""
        return self.get_object().department

    def get_form_kwargs(self):
        """Pass the current user to the form for department scoping."""
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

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


class DepartmentOKRDeleteView(LoginRequiredMixin, DepartmentAccessMixin, DeleteView):
    """Delete a Department OKR.

    Admins can delete any Department OKR. Department heads can only
    delete OKRs belonging to their assigned department.
    """

    model = DepartmentOKR
    success_url = reverse_lazy('okr_dashboard:department_okr_list')
    template_name = 'okr_dashboard/department_okr_confirm_delete.html'

    def get_object_department(self):
        """Return the department of the Department OKR being deleted."""
        return self.get_object().department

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


class KeyResultListView(LoginRequiredMixin, DepartmentAccessMixin, TemplateView):
    """List key results.

    Admins see all key results. Department heads see only key results
    linked to their department's OKRs.
    """

    template_name = 'okr_dashboard/key_result_list.html'

    def get_context_data(self, **kwargs):
        """Return key results filtered by the user's department scope."""
        context = super().get_context_data(**kwargs)
        queryset = KeyResult.objects.all().select_related(
            'department_okr', 'department_okr__department', 'owner'
        )
        department = self.get_user_department()
        if department is not None:
            queryset = queryset.filter(
                department_okr__department=department
            )
        context['key_results'] = queryset
        return context


class KeyResultCreateView(LoginRequiredMixin, DepartmentAccessMixin, CreateView):
    """Create a new key result.

    Admins can create key results for any Department OKR. Department
    heads can only create key results for their department's OKRs.
    """

    model = KeyResult
    form_class = KeyResultForm
    success_url = reverse_lazy('okr_dashboard:key_result_list')
    template_name = 'okr_dashboard/key_result_form.html'

    def get_form_kwargs(self):
        """Pass the current user to the form for department scoping."""
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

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


class KeyResultUpdateView(LoginRequiredMixin, DepartmentAccessMixin, UpdateView):
    """Update an existing key result.

    Admins can edit any key result. Department heads can only edit key
    results linked to their department's OKRs.
    """

    model = KeyResult
    form_class = KeyResultForm
    success_url = reverse_lazy('okr_dashboard:key_result_list')
    template_name = 'okr_dashboard/key_result_form.html'

    def get_object_department(self):
        """Return the department of the key result being edited."""
        return self.get_object().department_okr.department

    def get_form_kwargs(self):
        """Pass the current user to the form for department scoping."""
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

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


class KeyResultDeleteView(LoginRequiredMixin, DepartmentAccessMixin, DeleteView):
    """Delete a key result.

    Admins can delete any key result. Department heads can only delete
    key results linked to their department's OKRs.
    """

    model = KeyResult
    success_url = reverse_lazy('okr_dashboard:key_result_list')
    template_name = 'okr_dashboard/key_result_confirm_delete.html'

    def get_object_department(self):
        """Return the department of the key result being deleted."""
        return self.get_object().department_okr.department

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


class InitiativeListView(LoginRequiredMixin, DepartmentAccessMixin, TemplateView):
    """List initiatives.

    Admins see all initiatives. Department heads see only initiatives
    linked to their department's OKRs via key results.
    """

    template_name = 'okr_dashboard/initiative_list.html'

    def get_context_data(self, **kwargs):
        """Return initiatives filtered by the user's department scope."""
        context = super().get_context_data(**kwargs)
        queryset = Initiative.objects.all().select_related(
            'key_result', 'key_result__department_okr__department', 'owner'
        )
        department = self.get_user_department()
        if department is not None:
            queryset = queryset.filter(
                key_result__department_okr__department=department
            )
        context['initiatives'] = queryset
        return context


class InitiativeCreateView(LoginRequiredMixin, DepartmentAccessMixin, CreateView):
    """Create a new initiative.

    Admins can create initiatives for any key result. Department heads
    can only create initiatives for key results under their department's OKRs.
    """

    model = Initiative
    form_class = InitiativeForm
    success_url = reverse_lazy('okr_dashboard:initiative_list')
    template_name = 'okr_dashboard/initiative_form.html'

    def get_form_kwargs(self):
        """Pass the current user to the form for department scoping."""
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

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


class InitiativeUpdateView(LoginRequiredMixin, DepartmentAccessMixin, UpdateView):
    """Update an existing initiative.

    Admins can edit any initiative. Department heads can only edit
    initiatives linked to their department's OKRs via key results.
    """

    model = Initiative
    form_class = InitiativeForm
    success_url = reverse_lazy('okr_dashboard:initiative_list')
    template_name = 'okr_dashboard/initiative_form.html'

    def get_object_department(self):
        """Return the department of the initiative being edited."""
        return self.get_object().key_result.department_okr.department

    def get_form_kwargs(self):
        """Pass the current user to the form for department scoping."""
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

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


class InitiativeDeleteView(LoginRequiredMixin, DepartmentAccessMixin, DeleteView):
    """Delete an initiative.

    Admins can delete any initiative. Department heads can only delete
    initiatives linked to their department's OKRs via key results.
    """

    model = Initiative
    success_url = reverse_lazy('okr_dashboard:initiative_list')
    template_name = 'okr_dashboard/initiative_confirm_delete.html'

    def get_object_department(self):
        """Return the department of the initiative being deleted."""
        return self.get_object().key_result.department_okr.department

    def form_valid(self, form):
        """Display a success message after initiative deletion."""
        messages.success(
            self.request,
            f'Initiative "{self.object.title}" deleted successfully.'
        )
        return super().form_valid(form)


# ---------------------------------------------------------------------------
# Department OKR Creation Wizard
# ---------------------------------------------------------------------------

WIZARD_SESSION_KEYS = [
    'wizard_dept_okr',
    'wizard_key_results',
    'wizard_initiatives',
]


class DepartmentOKRWizardView(LoginRequiredMixin, DepartmentAccessMixin, View):
    """Multi-step wizard for creating a Department OKR with Key Results and Initiatives.

    Step 1: Department OKR details
    Step 2: Key Results (at least one required)
    Step 3: Initiatives for each Key Result (optional)
    Step 4: Review and confirm creation

    All intermediate data is stored in the user's session. The final save
    is wrapped in transaction.atomic() to ensure data integrity.

    Admins can create OKRs for any department. Department heads can only
    create OKRs for their assigned department; the department field is
    pre-selected and locked.
    """

    def dispatch(self, request, *args, **kwargs):
        """Route to the appropriate step handler based on the URL parameter."""
        self.step = kwargs.get('step', 1)
        if self.step < 1 or self.step > 4:
            return redirect('okr_dashboard:department_okr_create', step=1)
        return super().dispatch(request, *args, **kwargs)

    def get(self, request, *args, **kwargs):
        """Handle GET requests for each wizard step."""
        handler = getattr(self, f'_get_step_{self.step}')
        return handler(request)

    def post(self, request, *args, **kwargs):
        """Handle POST requests for each wizard step."""
        handler = getattr(self, f'_post_step_{self.step}')
        return handler(request)

    # -- Step 1: Department OKR ------------------------------------------

    def _get_step_1(self, request):
        """Render the Department OKR form, pre-populated from session if available."""
        initial = {}
        session_data = request.session.get('wizard_dept_okr')
        if session_data:
            initial = {
                'company_okr': session_data.get('company_okr'),
                'department': session_data.get('department'),
                'title': session_data.get('title', ''),
                'description': session_data.get('description', ''),
                'owner': session_data.get('owner'),
                'target_date': session_data.get('target_date', ''),
            }
        form = WizardDepartmentOKRForm(initial=initial, user=request.user)
        return self._render(request, 'okr_dashboard/wizard/step1_department_okr.html', {
            'form': form,
            'current_step': 1,
        })

    def _post_step_1(self, request):
        """Validate and store Department OKR data in the session."""
        form = WizardDepartmentOKRForm(request.POST, user=request.user)
        if form.is_valid():
            data = form.cleaned_data
            request.session['wizard_dept_okr'] = {
                'company_okr': data['company_okr'].pk,
                'department': data['department'].pk,
                'title': data['title'],
                'description': data.get('description') or '',
                'owner': data['owner'].pk if data.get('owner') else None,
                'target_date': data['target_date'].isoformat() if data.get('target_date') else '',
            }
            return redirect('okr_dashboard:department_okr_create', step=2)
        return self._render(request, 'okr_dashboard/wizard/step1_department_okr.html', {
            'form': form,
            'current_step': 1,
        })

    # -- Step 2: Key Results ---------------------------------------------

    def _get_step_2(self, request):
        """Render the Key Result formset, pre-populated from session if available."""
        if not request.session.get('wizard_dept_okr'):
            messages.warning(request, 'Please complete step 1 first.')
            return redirect('okr_dashboard:department_okr_create', step=1)

        session_krs = request.session.get('wizard_key_results', [])
        if session_krs:
            formset = WizardKeyResultFormSet(
                queryset=KeyResult.objects.none(),
                initial=self._deserialize_key_results_for_initial(session_krs),
            )
            # Adjust TOTAL_FORMS to match the initial data count
            formset.extra = len(session_krs)
        else:
            formset = WizardKeyResultFormSet(queryset=KeyResult.objects.none())

        dept_okr_data = self._get_dept_okr_display(request)
        return self._render(request, 'okr_dashboard/wizard/step2_key_results.html', {
            'formset': formset,
            'dept_okr_data': dept_okr_data,
            'current_step': 2,
        })

    def _post_step_2(self, request):
        """Validate the Key Result formset and store in session."""
        if not request.session.get('wizard_dept_okr'):
            messages.warning(request, 'Please complete step 1 first.')
            return redirect('okr_dashboard:department_okr_create', step=1)

        formset = WizardKeyResultFormSet(request.POST, queryset=KeyResult.objects.none())
        if formset.is_valid():
            key_results = []
            for form in formset:
                if form.cleaned_data and not form.cleaned_data.get('DELETE'):
                    data = form.cleaned_data
                    key_results.append({
                        'title': data['title'],
                        'description': data.get('description') or '',
                        'owner': data['owner'].pk if data.get('owner') else None,
                        'type': data['type'],
                        'target_value': str(data['target_value']),
                        'unit': data.get('unit') or '',
                    })
            if not key_results:
                messages.error(request, 'At least one Key Result is required.')
                dept_okr_data = self._get_dept_okr_display(request)
                return self._render(request, 'okr_dashboard/wizard/step2_key_results.html', {
                    'formset': formset,
                    'dept_okr_data': dept_okr_data,
                    'current_step': 2,
                })
            request.session['wizard_key_results'] = key_results
            # Clear initiatives when KRs change so step 3 starts fresh
            if 'wizard_initiatives' in request.session:
                del request.session['wizard_initiatives']
            return redirect('okr_dashboard:department_okr_create', step=3)

        dept_okr_data = self._get_dept_okr_display(request)
        return self._render(request, 'okr_dashboard/wizard/step2_key_results.html', {
            'formset': formset,
            'dept_okr_data': dept_okr_data,
            'current_step': 2,
        })

    # -- Step 3: Initiatives ---------------------------------------------

    def _get_step_3(self, request):
        """Render Initiative formsets for each Key Result."""
        if not request.session.get('wizard_dept_okr'):
            messages.warning(request, 'Please complete step 1 first.')
            return redirect('okr_dashboard:department_okr_create', step=1)
        if not request.session.get('wizard_key_results'):
            messages.warning(request, 'Please complete step 2 first.')
            return redirect('okr_dashboard:department_okr_create', step=2)

        key_results = request.session['wizard_key_results']
        session_initiatives = request.session.get('wizard_initiatives', {})
        kr_formsets = []

        for idx, kr in enumerate(key_results):
            prefix = f'initiatives_{idx}'
            saved = session_initiatives.get(str(idx), [])
            if saved:
                formset = WizardInitiativeFormSet(
                    queryset=Initiative.objects.none(),
                    prefix=prefix,
                    initial=self._deserialize_initiatives_for_initial(saved),
                )
                formset.extra = len(saved)
            else:
                formset = WizardInitiativeFormSet(
                    queryset=Initiative.objects.none(),
                    prefix=prefix,
                )
            kr_formsets.append({
                'kr_title': kr['title'],
                'kr_index': idx,
                'formset': formset,
            })

        return self._render(request, 'okr_dashboard/wizard/step3_initiatives.html', {
            'kr_formsets': kr_formsets,
            'current_step': 3,
        })

    def _post_step_3(self, request):
        """Validate Initiative formsets and store in session."""
        if not request.session.get('wizard_dept_okr'):
            messages.warning(request, 'Please complete step 1 first.')
            return redirect('okr_dashboard:department_okr_create', step=1)
        if not request.session.get('wizard_key_results'):
            messages.warning(request, 'Please complete step 2 first.')
            return redirect('okr_dashboard:department_okr_create', step=2)

        key_results = request.session['wizard_key_results']
        all_valid = True
        kr_formsets = []
        initiatives_data = {}

        for idx, kr in enumerate(key_results):
            prefix = f'initiatives_{idx}'
            formset = WizardInitiativeFormSet(
                request.POST,
                queryset=Initiative.objects.none(),
                prefix=prefix,
            )
            kr_formsets.append({
                'kr_title': kr['title'],
                'kr_index': idx,
                'formset': formset,
            })
            if formset.is_valid():
                initiatives = []
                for form in formset:
                    if form.cleaned_data and not form.cleaned_data.get('DELETE'):
                        data = form.cleaned_data
                        initiatives.append({
                            'title': data['title'],
                            'description': data.get('description') or '',
                            'owner': data['owner'].pk if data.get('owner') else None,
                            'status': data.get('status', 'todo'),
                            'start_date': data['start_date'].isoformat() if data.get('start_date') else '',
                            'end_date': data['end_date'].isoformat() if data.get('end_date') else '',
                            'budget': str(data['budget']) if data.get('budget') is not None else '',
                        })
                initiatives_data[str(idx)] = initiatives
            else:
                all_valid = False

        if all_valid:
            request.session['wizard_initiatives'] = initiatives_data
            return redirect('okr_dashboard:department_okr_create', step=4)

        return self._render(request, 'okr_dashboard/wizard/step3_initiatives.html', {
            'kr_formsets': kr_formsets,
            'current_step': 3,
        })

    # -- Step 4: Review & Create -----------------------------------------

    def _get_step_4(self, request):
        """Render the review page with all collected data."""
        if not request.session.get('wizard_dept_okr'):
            messages.warning(request, 'Please complete step 1 first.')
            return redirect('okr_dashboard:department_okr_create', step=1)
        if not request.session.get('wizard_key_results'):
            messages.warning(request, 'Please complete step 2 first.')
            return redirect('okr_dashboard:department_okr_create', step=2)

        dept_okr_data = self._get_dept_okr_display(request)
        key_results = request.session['wizard_key_results']
        initiatives_data = request.session.get('wizard_initiatives', {})

        # Build review data with display names
        review_krs = []
        for idx, kr in enumerate(key_results):
            owner_name = ''
            if kr.get('owner'):
                try:
                    owner = User.objects.get(pk=kr['owner'])
                    owner_name = owner.get_full_name() or owner.username
                except User.DoesNotExist:
                    owner_name = 'Unknown'

            kr_initiatives = []
            for init_data in initiatives_data.get(str(idx), []):
                init_owner_name = ''
                if init_data.get('owner'):
                    try:
                        init_owner = User.objects.get(pk=init_data['owner'])
                        init_owner_name = init_owner.get_full_name() or init_owner.username
                    except User.DoesNotExist:
                        init_owner_name = 'Unknown'
                status_display = dict(Initiative.STATUS_CHOICES).get(
                    init_data.get('status', 'todo'), init_data.get('status', 'todo')
                )
                kr_initiatives.append({
                    **init_data,
                    'owner_name': init_owner_name,
                    'status_display': status_display,
                })

            type_display = dict(KeyResult.TYPE_CHOICES).get(kr.get('type', 'numeric'), kr.get('type', ''))
            review_krs.append({
                **kr,
                'owner_name': owner_name,
                'type_display': type_display,
                'initiatives': kr_initiatives,
            })

        return self._render(request, 'okr_dashboard/wizard/step4_review.html', {
            'dept_okr_data': dept_okr_data,
            'review_krs': review_krs,
            'current_step': 4,
        })

    def _post_step_4(self, request):
        """Create all objects inside a transaction."""
        if not request.session.get('wizard_dept_okr'):
            messages.warning(request, 'Please complete step 1 first.')
            return redirect('okr_dashboard:department_okr_create', step=1)
        if not request.session.get('wizard_key_results'):
            messages.warning(request, 'Please complete step 2 first.')
            return redirect('okr_dashboard:department_okr_create', step=2)

        dept_okr_session = request.session['wizard_dept_okr']
        key_results_session = request.session['wizard_key_results']
        initiatives_session = request.session.get('wizard_initiatives', {})

        # Server-side validation: department heads can only create for their department
        if request.user.is_department_head:
            user_dept = request.user.department
            if user_dept is None or dept_okr_session['department'] != user_dept.pk:
                messages.error(
                    request,
                    'You can only create OKRs for your own department.'
                )
                return redirect('okr_dashboard:department_okr_create', step=1)

        try:
            with transaction.atomic():
                # Create Department OKR
                dept_okr = DepartmentOKR.objects.create(
                    company_okr_id=dept_okr_session['company_okr'],
                    department_id=dept_okr_session['department'],
                    title=dept_okr_session['title'],
                    description=dept_okr_session.get('description', ''),
                    owner_id=dept_okr_session.get('owner'),
                    target_date=dept_okr_session.get('target_date') or None,
                )

                # Create Key Results
                for idx, kr_data in enumerate(key_results_session):
                    target_value = Decimal(kr_data['target_value'])
                    kr = KeyResult.objects.create(
                        department_okr=dept_okr,
                        title=kr_data['title'],
                        description=kr_data.get('description', ''),
                        owner_id=kr_data.get('owner'),
                        type=kr_data.get('type', 'numeric'),
                        target_value=target_value,
                        unit=kr_data.get('unit', ''),
                    )

                    # Create Initiatives for this Key Result
                    for init_data in initiatives_session.get(str(idx), []):
                        budget = None
                        if init_data.get('budget'):
                            try:
                                budget = Decimal(init_data['budget'])
                            except (InvalidOperation, ValueError):
                                budget = None
                        Initiative.objects.create(
                            key_result=kr,
                            title=init_data['title'],
                            description=init_data.get('description', ''),
                            owner_id=init_data.get('owner'),
                            status=init_data.get('status', 'todo'),
                            start_date=init_data.get('start_date') or None,
                            end_date=init_data.get('end_date') or None,
                            budget=budget,
                        )

            # Clear wizard session data
            for key in WIZARD_SESSION_KEYS:
                request.session.pop(key, None)

            logger.info(
                'Department OKR "%s" created via wizard by user %s',
                dept_okr.title,
                request.user.username,
            )
            messages.success(
                request,
                f'Department OKR "{dept_okr.title}" and all related Key Results '
                f'and Initiatives created successfully.'
            )
            return redirect('okr_dashboard:department_okr_list')

        except Exception:
            logger.exception('Error creating Department OKR via wizard')
            messages.error(
                request,
                'An error occurred while creating the Department OKR. Please try again.'
            )
            return redirect('okr_dashboard:department_okr_create', step=4)

    # -- Helper methods --------------------------------------------------

    def _render(self, request, template, context):
        """Render a template with the given context using Django's template engine.

        Parameters:
            request: The HTTP request object.
            template: Path to the template file.
            context: Dictionary of context data for the template.

        Returns:
            An HttpResponse with the rendered template.
        """
        from django.template.loader import render_to_string
        from django.http import HttpResponse
        context['request'] = request
        context['user'] = request.user
        html = render_to_string(template, context, request=request)
        return HttpResponse(html)

    def _get_dept_okr_display(self, request):
        """Build a display-friendly dict from the session's Department OKR data.

        Parameters:
            request: The HTTP request object containing session data.

        Returns:
            A dictionary with display names for FK fields (company_okr, department, owner).
        """
        data = request.session.get('wizard_dept_okr', {})
        result = dict(data)

        # Look up display names for FK fields
        try:
            result['company_okr_name'] = str(
                CompanyOKR.objects.get(pk=data['company_okr'])
            )
        except (CompanyOKR.DoesNotExist, KeyError):
            result['company_okr_name'] = 'Unknown'

        try:
            result['department_name'] = str(
                Department.objects.get(pk=data['department'])
            )
        except (Department.DoesNotExist, KeyError):
            result['department_name'] = 'Unknown'

        if data.get('owner'):
            try:
                owner = User.objects.get(pk=data['owner'])
                result['owner_name'] = owner.get_full_name() or owner.username
            except User.DoesNotExist:
                result['owner_name'] = 'Unknown'
        else:
            result['owner_name'] = 'Not assigned'

        return result

    @staticmethod
    def _deserialize_key_results_for_initial(session_krs):
        """Convert session-stored Key Result dicts back to form initial data.

        Parameters:
            session_krs: List of dicts from session['wizard_key_results'].

        Returns:
            List of dicts suitable for formset initial parameter.
        """
        initial = []
        for kr in session_krs:
            initial.append({
                'title': kr.get('title', ''),
                'description': kr.get('description', ''),
                'owner': kr.get('owner'),
                'type': kr.get('type', 'numeric'),
                'target_value': kr.get('target_value', ''),
                'unit': kr.get('unit', ''),
            })
        return initial

    @staticmethod
    def _deserialize_initiatives_for_initial(saved_initiatives):
        """Convert session-stored Initiative dicts back to form initial data.

        Parameters:
            saved_initiatives: List of dicts from session['wizard_initiatives'][idx].

        Returns:
            List of dicts suitable for formset initial parameter.
        """
        initial = []
        for init in saved_initiatives:
            initial.append({
                'title': init.get('title', ''),
                'description': init.get('description', ''),
                'owner': init.get('owner'),
                'status': init.get('status', 'todo'),
                'start_date': init.get('start_date', ''),
                'end_date': init.get('end_date', ''),
                'budget': init.get('budget', ''),
            })
        return initial


@login_required
def department_okr_create_cancel(request):
    """Cancel the wizard and clear all session data.

    Clears all wizard-related session keys and redirects to the
    Department OKR list with an informational message.
    """
    for key in WIZARD_SESSION_KEYS:
        request.session.pop(key, None)
    messages.info(request, 'OKR creation wizard cancelled.')
    return redirect('okr_dashboard:department_okr_list')
