"""Forms for user and department management in the OKR dashboard."""

from django import forms
from django.contrib.auth.hashers import make_password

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
            'role': forms.Select(attrs={'class': 'form-select'}),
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
            'role': forms.Select(attrs={'class': 'form-select'}),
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
            'lead': forms.Select(attrs={'class': 'form-select'}),
        }


class DepartmentOKRForm(forms.ModelForm):
    """Form for creating and updating Department OKRs."""

    class Meta:
        model = DepartmentOKR
        fields = [
            'company_okr', 'department', 'title', 'description',
            'owner', 'status', 'target_date',
        ]
        widgets = {
            'company_okr': forms.Select(attrs={'class': 'form-select'}),
            'department': forms.Select(attrs={'class': 'form-select'}),
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
            }),
            'owner': forms.Select(attrs={'class': 'form-select'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'target_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
            }),
        }


class KeyResultForm(forms.ModelForm):
    """Form for creating and updating key results."""

    class Meta:
        model = KeyResult
        fields = [
            'department_okr', 'title', 'description', 'owner',
            'type', 'target_value', 'current_value', 'unit', 'status',
        ]
        widgets = {
            'department_okr': forms.Select(attrs={'class': 'form-select'}),
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
            }),
            'owner': forms.Select(attrs={'class': 'form-select'}),
            'type': forms.Select(attrs={'class': 'form-select'}),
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
            'status': forms.Select(attrs={'class': 'form-select'}),
        }


class InitiativeForm(forms.ModelForm):
    """Form for creating and updating initiatives."""

    class Meta:
        model = Initiative
        fields = [
            'key_result', 'title', 'description', 'owner',
            'status', 'start_date', 'end_date', 'budget', 'actual_spend',
        ]
        widgets = {
            'key_result': forms.Select(attrs={'class': 'form-select'}),
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
            }),
            'owner': forms.Select(attrs={'class': 'form-select'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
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
