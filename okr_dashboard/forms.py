"""Forms for user and department management in the OKR dashboard."""

from django import forms
from django.contrib.auth.hashers import make_password
from django.forms import modelformset_factory

from .models import User, Department, DepartmentOKR, KeyResult, Initiative


class UserCreateForm(forms.ModelForm):
    """Form for creating a new user with password."""

    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
        help_text="Enter a strong password for the user.",
    )

    class Meta:
        model = User
        fields = [
            'username', 'email', 'first_name', 'last_name',
            'password', 'role', 'is_active',
        ]
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'role': forms.Select(attrs={'class': 'form-control select2bs4'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def save(self, commit=True):
        """Hash the password before saving."""
        user = super().save(commit=False)
        user.password = make_password(self.cleaned_data['password'])
        if commit:
            user.save()
        return user


class UserUpdateForm(forms.ModelForm):
    """Form for updating an existing user. Password is optional."""

    password = forms.CharField(
        required=False,
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
        help_text="Leave blank to keep the current password.",
    )

    class Meta:
        model = User
        fields = [
            'username', 'email', 'first_name', 'last_name',
            'password', 'role', 'is_active',
        ]
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'role': forms.Select(attrs={'class': 'form-control select2bs4'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def save(self, commit=True):
        """Hash the password only if a new one was provided."""
        user = super().save(commit=False)
        password = self.cleaned_data.get('password')
        if password:
            user.password = make_password(password)
        else:
            # Keep the existing password from the database
            user.password = User.objects.get(pk=user.pk).password
        if commit:
            user.save()
        return user


class DepartmentForm(forms.ModelForm):
    """Form for creating and updating departments."""

    class Meta:
        model = Department
        fields = ['name', 'description', 'lead']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
            }),
            'lead': forms.Select(attrs={'class': 'form-control select2bs4'}),
        }

    def __init__(self, *args, **kwargs):
        """Set descriptive empty labels for dropdown fields."""
        super().__init__(*args, **kwargs)
        self.fields['lead'].empty_label = '- Select Lead -'


class DepartmentOKRForm(forms.ModelForm):
    """Form for creating and updating Department OKRs.

    Accepts an optional ``user`` keyword argument. When the user is a
    department head, the department dropdown is restricted to their
    department only and the widget is made read-only.
    """

    class Meta:
        model = DepartmentOKR
        fields = [
            'company_okr', 'department', 'title', 'description',
            'owner', 'status', 'target_date',
        ]
        widgets = {
            'company_okr': forms.Select(attrs={'class': 'form-control select2bs4'}),
            'department': forms.Select(attrs={'class': 'form-control select2bs4'}),
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
            }),
            'owner': forms.Select(attrs={'class': 'form-control select2bs4'}),
            'status': forms.Select(attrs={'class': 'form-control select2bs4'}),
            'target_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
            }),
        }

    def __init__(self, *args, **kwargs):
        """Set descriptive empty labels and scope fields for department heads."""
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        self.fields['company_okr'].empty_label = '- Select Company OKR -'
        self.fields['department'].empty_label = '- Select Department -'
        self.fields['owner'].empty_label = '- Select Owner -'
        self.fields['status'].choices = [
            ('', '- Select Status -'),
        ] + [c for c in self.fields['status'].choices if c[0] != '']

        self._user = user
        if user and user.is_department_head:
            department = user.department
            if department:
                self.fields['department'].queryset = Department.objects.filter(
                    pk=department.pk
                )
                self.fields['department'].initial = department.pk
                self.fields['department'].widget.attrs['disabled'] = 'disabled'
                # Disabled fields are not submitted by browsers, so mark
                # the field as not required; clean() injects the value.
                self.fields['department'].required = False

    def clean_department(self):
        """Enforce the department for department head users.

        When the department field is disabled (department heads), the browser
        does not submit its value. This method injects the correct department
        server-side to prevent validation errors and ensure tenant isolation.

        Returns:
            The Department instance for the current user's department scope.
        """
        if self._user and self._user.is_department_head:
            department = self._user.department
            if department is None:
                raise forms.ValidationError(
                    'Your account is not assigned to a department.'
                )
            return department
        return self.cleaned_data.get('department')


class KeyResultForm(forms.ModelForm):
    """Form for creating and updating key results.

    Accepts an optional ``user`` keyword argument. When the user is a
    department head, the department_okr dropdown is restricted to OKRs
    belonging to their department.
    """

    class Meta:
        model = KeyResult
        fields = [
            'department_okr', 'title', 'description', 'owner',
            'type', 'target_value', 'current_value', 'unit', 'status',
        ]
        widgets = {
            'department_okr': forms.Select(attrs={'class': 'form-control select2bs4'}),
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
            }),
            'owner': forms.Select(attrs={'class': 'form-control select2bs4'}),
            'type': forms.Select(attrs={'class': 'form-control select2bs4'}),
            'target_value': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
            }),
            'current_value': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
            }),
            'unit': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., %, $, users, features',
            }),
            'status': forms.Select(attrs={'class': 'form-control select2bs4'}),
        }

    def __init__(self, *args, **kwargs):
        """Set descriptive empty labels and scope fields for department heads."""
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        self.fields['department_okr'].empty_label = '- Select Department OKR -'
        self.fields['owner'].empty_label = '- Select Owner -'
        self.fields['type'].choices = [
            ('', '- Select Type -'),
        ] + [c for c in self.fields['type'].choices if c[0] != '']
        self.fields['status'].choices = [
            ('', '- Select Status -'),
        ] + [c for c in self.fields['status'].choices if c[0] != '']

        if user and user.is_department_head:
            department = user.department
            if department:
                self.fields['department_okr'].queryset = (
                    DepartmentOKR.objects.filter(department=department)
                )


class InitiativeForm(forms.ModelForm):
    """Form for creating and updating initiatives.

    Accepts an optional ``user`` keyword argument. When the user is a
    department head, the key_result dropdown is restricted to key results
    under their department's OKRs.
    """

    class Meta:
        model = Initiative
        fields = [
            'key_result', 'title', 'description', 'owner',
            'status', 'start_date', 'end_date', 'budget', 'actual_spend',
        ]
        widgets = {
            'key_result': forms.Select(attrs={'class': 'form-control select2bs4'}),
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
            }),
            'owner': forms.Select(attrs={'class': 'form-control select2bs4'}),
            'status': forms.Select(attrs={'class': 'form-control select2bs4'}),
            'start_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
            }),
            'end_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
            }),
            'budget': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
            }),
            'actual_spend': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
            }),
        }

    def __init__(self, *args, **kwargs):
        """Set descriptive empty labels and scope fields for department heads."""
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        self.fields['key_result'].empty_label = '- Select Key Result -'
        self.fields['owner'].empty_label = '- Select Owner -'
        self.fields['status'].choices = [
            ('', '- Select Status -'),
        ] + [c for c in self.fields['status'].choices if c[0] != '']

        if user and user.is_department_head:
            department = user.department
            if department:
                self.fields['key_result'].queryset = (
                    KeyResult.objects.filter(
                        department_okr__department=department
                    )
                )


# ---------------------------------------------------------------------------
# Wizard Forms
# ---------------------------------------------------------------------------


class WizardDepartmentOKRForm(forms.ModelForm):
    """Form for step 1 of the Department OKR creation wizard.

    Captures the Department OKR details without status or progress,
    which use their model defaults (not_started and 0 respectively).

    Accepts an optional ``user`` keyword argument. When the user is a
    department head, the department dropdown is restricted to their
    department only and the widget is made read-only.
    """

    class Meta:
        model = DepartmentOKR
        fields = [
            'company_okr', 'department', 'title', 'description',
            'owner', 'target_date',
        ]
        widgets = {
            'company_okr': forms.Select(attrs={'class': 'form-control select2bs4'}),
            'department': forms.Select(attrs={'class': 'form-control select2bs4'}),
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'A clear, inspiring department-specific goal',
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Detailed description of the department objective',
            }),
            'owner': forms.Select(attrs={'class': 'form-control select2bs4'}),
            'target_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
            }),
        }

    def __init__(self, *args, **kwargs):
        """Set descriptive empty labels and scope fields for department heads."""
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        self.fields['company_okr'].empty_label = '- Select Company OKR -'
        self.fields['department'].empty_label = '- Select Department -'
        self.fields['owner'].empty_label = '- Select Owner -'

        self._user = user
        if user and user.is_department_head:
            department = user.department
            if department:
                self.fields['department'].queryset = Department.objects.filter(
                    pk=department.pk
                )
                self.fields['department'].initial = department.pk
                self.fields['department'].widget.attrs['disabled'] = 'disabled'
                # Disabled fields are not submitted by browsers, so mark
                # the field as not required; clean_department injects the value.
                self.fields['department'].required = False

    def clean_department(self):
        """Enforce the department for department head users.

        When the department field is disabled (department heads), the browser
        does not submit its value. This method injects the correct department
        server-side to prevent validation errors and ensure tenant isolation.

        Returns:
            The Department instance for the current user's department scope.
        """
        if self._user and self._user.is_department_head:
            department = self._user.department
            if department is None:
                raise forms.ValidationError(
                    'Your account is not assigned to a department.'
                )
            return department
        return self.cleaned_data.get('department')


class WizardKeyResultForm(forms.ModelForm):
    """Form for step 2 of the Department OKR creation wizard.

    Captures Key Result details without department_okr, current_value,
    status, or progress which are set during the final save step.
    """

    class Meta:
        model = KeyResult
        fields = [
            'title', 'description', 'owner', 'type',
            'target_value', 'unit',
        ]
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'A measurable outcome',
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Detailed description of the key result',
            }),
            'owner': forms.Select(attrs={'class': 'form-control select2bs4'}),
            'type': forms.Select(attrs={'class': 'form-control select2bs4'}),
            'target_value': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
            }),
            'unit': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., %, $, users, features',
            }),
        }

    def __init__(self, *args, **kwargs):
        """Set descriptive empty labels for dropdown fields."""
        super().__init__(*args, **kwargs)
        self.fields['owner'].empty_label = '- Select Owner -'
        self.fields['type'].choices = [
            ('', '- Select Type -'),
        ] + [c for c in self.fields['type'].choices if c[0] != '']


class WizardInitiativeForm(forms.ModelForm):
    """Form for step 3 of the Department OKR creation wizard.

    Captures Initiative details without key_result or actual_spend,
    which are set during the final save step.
    """

    class Meta:
        model = Initiative
        fields = [
            'title', 'description', 'owner', 'status',
            'start_date', 'end_date', 'budget',
        ]
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter initiative title',
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Enter initiative description',
            }),
            'owner': forms.Select(attrs={'class': 'form-control select2bs4'}),
            'status': forms.Select(attrs={'class': 'form-control select2bs4'}),
            'start_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
            }),
            'end_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
            }),
            'budget': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'placeholder': '0.00',
            }),
        }

    def __init__(self, *args, **kwargs):
        """Set descriptive empty labels for dropdown fields."""
        super().__init__(*args, **kwargs)
        self.fields['owner'].empty_label = '- Select Owner -'
        self.fields['status'].choices = [
            ('', '- Select Status -'),
        ] + [c for c in self.fields['status'].choices if c[0] != '']


WizardKeyResultFormSet = modelformset_factory(
    KeyResult,
    form=WizardKeyResultForm,
    extra=1,
    can_delete=True,
)

WizardInitiativeFormSet = modelformset_factory(
    Initiative,
    form=WizardInitiativeForm,
    extra=1,
    can_delete=True,
)
