from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings


class User(AbstractUser):
    """Extended User model with role-based access control."""

    class Role(models.TextChoices):
        ADMIN = "admin", "Admin"
        DEPARTMENT_HEAD = "department_head", "Department Head"
        TEAM_MEMBER = "team_member", "Team Member"

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.TEAM_MEMBER,
        help_text="User role for access control"
    )

    # Add related_name to avoid clashes with auth.User
    groups = models.ManyToManyField(
        'auth.Group',
        verbose_name='groups',
        blank=True,
        help_text='The groups this user belongs to.',
        related_name="okr_user_set",
        related_query_name="okr_user",
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        verbose_name='user permissions',
        blank=True,
        help_text='Specific permissions for this user.',
        related_name="okr_user_set",
        related_query_name="okr_user",
    )

    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'

    def __str__(self):
        return self.username

    @property
    def is_admin(self):
        return self.role == self.Role.ADMIN

    @property
    def is_department_head(self):
        """Check if the user has the Department Head role."""
        return self.role == self.Role.DEPARTMENT_HEAD

    @property
    def is_team_member(self):
        """Check if the user has the Team Member role."""
        return self.role == self.Role.TEAM_MEMBER

    @property
    def department(self):
        """Return the department this user leads, or None.

        Department heads are linked to departments via the Department.lead
        ForeignKey. This property provides a convenient shortcut to retrieve
        the first department the user leads, enabling consistent access
        patterns like ``user.department`` across RBAC logic.

        Returns:
            Department instance or None.
        """
        return self.led_departments.first()


class FiscalYear(models.Model):
    """Represents a fiscal year for OKR tracking."""

    year = models.IntegerField(unique=True, help_text="e.g., 2026, 2027")
    start_date = models.DateField(help_text="Start date of the fiscal year")
    end_date = models.DateField(help_text="End date of the fiscal year")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Fiscal Year'
        verbose_name_plural = 'Fiscal Years'
        ordering = ['-year']

    def __str__(self):
        return f"FY{self.year}"


class Cycle(models.Model):
    """Represents a time period (e.g., quarter) within a fiscal year."""

    name = models.CharField(
        max_length=100,
        help_text="e.g., Q1 2026, Q2 2026, Annual 2026"
    )
    fiscal_year = models.ForeignKey(
        FiscalYear,
        on_delete=models.CASCADE,
        related_name='cycles'
    )
    start_date = models.DateField()
    end_date = models.DateField()
    is_active = models.BooleanField(
        default=False,
        help_text="Indicates if this is the current active cycle"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Cycle'
        verbose_name_plural = 'Cycles'
        ordering = ['-fiscal_year__year', 'start_date']

    def __str__(self):
        return f"{self.name} ({self.fiscal_year.year})"


class Department(models.Model):
    """Represents company departments."""

    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)
    lead = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='led_departments',
        help_text="Department Lead user"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Department'
        verbose_name_plural = 'Departments'
        ordering = ['name']

    def __str__(self):
        return self.name


class CompanyOKR(models.Model):
    """High-level company-wide objective scoped to a fiscal year."""

    STATUS_CHOICES = [
        ('not_started', 'Not Started'),
        ('on_track', 'On Track'),
        ('at_risk', 'At Risk'),
        ('behind', 'Behind'),
        ('completed', 'Completed'),
    ]

    fiscal_year = models.ForeignKey(
        FiscalYear,
        on_delete=models.CASCADE,
        related_name='company_okrs',
        help_text="The fiscal year this company OKR belongs to"
    )
    title = models.CharField(
        max_length=255,
        help_text="A clear, inspiring company-wide goal"
    )
    description = models.TextField(
        blank=True,
        null=True,
        help_text="Detailed description of the company objective"
    )
    target_completion_date = models.DateField(null=True, blank=True)
    progress = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0.00,
        help_text="Overall progress percentage (0-100)"
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='not_started',
        help_text="Current status of the company OKR"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Company OKR'
        verbose_name_plural = 'Company OKRs'
        ordering = ['-fiscal_year__year', 'title']

    def __str__(self):
        return self.title

    def calculate_progress(self):
        """Calculate progress based on child Department OKRs."""
        dept_okrs = self.department_okrs.all()
        if not dept_okrs.exists():
            return 0.00
        total_progress = sum(okr.progress for okr in dept_okrs)
        return total_progress / dept_okrs.count()

    def update_progress(self):
        """Update progress and status based on child Department OKRs."""
        self.progress = self.calculate_progress()
        self.status = self._calculate_status()
        self.save()

    def _calculate_status(self):
        """Calculate status based on progress percentage."""
        if self.progress == 0:
            return 'not_started'
        elif self.progress >= 100:
            return 'completed'
        elif self.progress >= 90:
            return 'on_track'
        elif self.progress >= 70:
            return 'at_risk'
        else:
            return 'behind'


class DepartmentOKR(models.Model):
    """Department-specific objective linked to a Company OKR."""

    STATUS_CHOICES = [
        ('not_started', 'Not Started'),
        ('on_track', 'On Track'),
        ('at_risk', 'At Risk'),
        ('behind', 'Behind'),
        ('completed', 'Completed'),
    ]

    company_okr = models.ForeignKey(
        CompanyOKR,
        on_delete=models.CASCADE,
        related_name='department_okrs',
        help_text="Parent Company OKR"
    )
    department = models.ForeignKey(
        Department,
        on_delete=models.CASCADE,
        related_name='department_okrs'
    )
    title = models.CharField(
        max_length=255,
        help_text="A clear, inspiring department-specific goal"
    )
    description = models.TextField(
        blank=True,
        null=True,
        help_text="Detailed description of the department objective"
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='owned_department_okrs',
        help_text="Department Lead responsible for this OKR"
    )
    target_date = models.DateField(null=True, blank=True)
    progress = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0.00,
        help_text="Overall progress percentage (0-100)"
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='not_started',
        help_text="Current status of the department OKR"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Department OKR'
        verbose_name_plural = 'Department OKRs'
        ordering = ['department__name', 'title']

    def __str__(self):
        return f"{self.department.name}: {self.title}"

    def calculate_progress(self):
        """Calculate progress based on child Key Results."""
        key_results = self.key_results.all()
        if not key_results.exists():
            return 0.00
        total_progress = sum(kr.progress for kr in key_results)
        return total_progress / key_results.count()

    def update_progress(self):
        """Update progress and status, then cascade to parent."""
        self.progress = self.calculate_progress()
        self.status = self._calculate_status()
        self.save()
        # Cascade update to parent Company OKR
        self.company_okr.update_progress()

    def _calculate_status(self):
        """Calculate status based on progress percentage."""
        if self.progress == 0:
            return 'not_started'
        elif self.progress >= 100:
            return 'completed'
        elif self.progress >= 90:
            return 'on_track'
        elif self.progress >= 70:
            return 'at_risk'
        else:
            return 'behind'


class KeyResult(models.Model):
    """Measurable outcome for a Department OKR."""

    STATUS_CHOICES = [
        ('not_started', 'Not Started'),
        ('on_track', 'On Track'),
        ('at_risk', 'At Risk'),
        ('behind', 'Behind'),
        ('completed', 'Completed'),
    ]

    TYPE_CHOICES = [
        ('numeric', 'Numeric'),
        ('percentage', 'Percentage'),
        ('boolean', 'Boolean'),
    ]

    department_okr = models.ForeignKey(
        DepartmentOKR,
        on_delete=models.CASCADE,
        related_name='key_results',
        help_text="Parent Department OKR"
    )
    title = models.CharField(
        max_length=255,
        help_text="A measurable outcome"
    )
    description = models.TextField(
        blank=True,
        null=True,
        help_text="Detailed description of the key result"
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='owned_key_results',
        help_text="Owner of the Key Result"
    )
    type = models.CharField(
        max_length=20,
        choices=TYPE_CHOICES,
        default='numeric',
        help_text="Type of key result measurement"
    )
    target_value = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="The goal value to achieve"
    )
    current_value = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0.00,
        help_text="The current progress value"
    )
    unit = models.CharField(
        max_length=50,
        blank=True,
        help_text="e.g., %, $, users, features"
    )
    progress = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0.00,
        help_text="Calculated progress percentage (0-100)"
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='not_started',
        help_text="Current status of the key result"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Key Result'
        verbose_name_plural = 'Key Results'
        ordering = ['department_okr__department__name', 'title']

    def __str__(self):
        return f"{self.title} ({self.progress}%)"

    def calculate_progress(self):
        """Calculate progress based on current/target values."""
        if self.target_value == 0:
            return 0.00
        progress = (self.current_value / self.target_value) * 100
        return min(progress, 100.00)  # Cap at 100%

    def update_progress(self):
        """Update progress and status, then cascade to parent."""
        self.progress = self.calculate_progress()
        self.status = self._calculate_status()
        self.save()
        # Cascade update to parent Department OKR
        self.department_okr.update_progress()

    def _calculate_status(self):
        """Calculate status based on progress percentage."""
        if self.progress == 0:
            return 'not_started'
        elif self.progress >= 100:
            return 'completed'
        elif self.progress >= 90:
            return 'on_track'
        elif self.progress >= 70:
            return 'at_risk'
        else:
            return 'behind'


class Initiative(models.Model):
    """Specific project or task supporting a Key Result."""

    STATUS_CHOICES = [
        ('todo', 'To Do'),
        ('in_progress', 'In Progress'),
        ('done', 'Done'),
    ]

    key_result = models.ForeignKey(
        KeyResult,
        on_delete=models.CASCADE,
        related_name='initiatives',
        help_text="Parent Key Result"
    )
    title = models.CharField(
        max_length=255,
        help_text="A specific project or task"
    )
    description = models.TextField(blank=True, null=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='owned_initiatives',
        help_text="Owner of the Initiative"
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='todo',
        help_text="Current status of the initiative"
    )
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    budget = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Allocated budget for the initiative"
    )
    actual_spend = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Actual expenditure on the initiative"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Initiative'
        verbose_name_plural = 'Initiatives'
        ordering = ['key_result__title', 'title']

    def __str__(self):
        return self.title


class StatusChangeLog(models.Model):
    """Audit trail for all status changes."""

    ENTITY_TYPES = [
        ('company_okr', 'Company OKR'),
        ('department_okr', 'Department OKR'),
        ('key_result', 'Key Result'),
        ('initiative', 'Initiative'),
    ]

    entity_type = models.CharField(
        max_length=20,
        choices=ENTITY_TYPES
    )
    entity_id = models.IntegerField()
    entity_title = models.CharField(
        max_length=255,
        blank=True,
        help_text="Title of the entity for reference"
    )
    old_status = models.CharField(max_length=20)
    new_status = models.CharField(max_length=20)
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='status_changes'
    )
    changed_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True, null=True)

    class Meta:
        verbose_name = 'Status Change Log'
        verbose_name_plural = 'Status Change Logs'
        ordering = ['-changed_at']

    def __str__(self):
        return (
            f"{self.entity_type}: {self.entity_title} "
            f"({self.old_status} → {self.new_status})"
        )


class ProgressUpdate(models.Model):
    """Tracks progress updates for Key Results."""

    key_result = models.ForeignKey(
        KeyResult,
        on_delete=models.CASCADE,
        related_name='progress_updates'
    )
    previous_value = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )
    new_value = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='progress_updates'
    )
    updated_at = models.DateTimeField(auto_now_add=True)
    comment = models.TextField(blank=True, null=True)

    class Meta:
        verbose_name = 'Progress Update'
        verbose_name_plural = 'Progress Updates'
        ordering = ['-updated_at']

    def __str__(self):
        return (
            f"{self.key_result.title}: "
            f"{self.previous_value} → {self.new_value}"
        )
