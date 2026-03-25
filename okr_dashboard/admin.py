from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import (
    User,
    FiscalYear,
    Cycle,
    Department,
    CompanyOKR,
    DepartmentOKR,
    KeyResult,
    Initiative,
    StatusChangeLog,
    ProgressUpdate,
)


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Custom User admin with role field."""

    list_display = (
        'username', 'email', 'first_name', 'last_name', 'role', 'is_staff'
    )
    list_filter = ('role', 'is_staff', 'is_superuser', 'is_active')
    search_fields = ('username', 'first_name', 'last_name', 'email')

    fieldsets = BaseUserAdmin.fieldsets + (
        ('Role', {'fields': ('role',)}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Role', {'fields': ('role',)}),
    )


@admin.register(FiscalYear)
class FiscalYearAdmin(admin.ModelAdmin):
    """FiscalYear admin configuration."""

    list_display = ('year', 'start_date', 'end_date', 'created_at')
    search_fields = ('year',)
    ordering = ('-year',)


@admin.register(Cycle)
class CycleAdmin(admin.ModelAdmin):
    """Cycle admin configuration."""

    list_display = (
        'name', 'fiscal_year', 'start_date', 'end_date', 'is_active'
    )
    list_filter = ('fiscal_year', 'is_active')
    search_fields = ('name',)
    ordering = ('-fiscal_year__year', 'start_date')


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    """Department admin configuration."""

    list_display = ('name', 'lead', 'created_at')
    search_fields = ('name',)
    ordering = ('name',)


@admin.register(CompanyOKR)
class CompanyOKRAdmin(admin.ModelAdmin):
    """CompanyOKR admin configuration."""

    list_display = (
        'title', 'cycle', 'progress', 'status',
        'target_completion_date', 'updated_at'
    )
    list_filter = ('cycle', 'status', 'cycle__fiscal_year')
    search_fields = ('title', 'description')
    readonly_fields = ('progress', 'created_at', 'updated_at')
    ordering = ('-cycle__fiscal_year__year', 'title')

    fieldsets = (
        (None, {
            'fields': ('cycle', 'title', 'description')
        }),
        ('Dates', {
            'fields': ('target_completion_date',)
        }),
        ('Progress', {
            'fields': ('progress', 'status')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(DepartmentOKR)
class DepartmentOKRAdmin(admin.ModelAdmin):
    """DepartmentOKR admin configuration."""

    list_display = (
        'title', 'department', 'company_okr', 'owner',
        'progress', 'status', 'target_date'
    )
    list_filter = (
        'department', 'status',
        'company_okr__cycle', 'company_okr__cycle__fiscal_year'
    )
    search_fields = ('title', 'description', 'owner__username')
    readonly_fields = ('progress', 'created_at', 'updated_at')
    ordering = ('department__name', 'title')

    fieldsets = (
        (None, {
            'fields': ('company_okr', 'department', 'title', 'description')
        }),
        ('Ownership & Dates', {
            'fields': ('owner', 'target_date')
        }),
        ('Progress', {
            'fields': ('progress', 'status')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(KeyResult)
class KeyResultAdmin(admin.ModelAdmin):
    """KeyResult admin configuration."""

    list_display = (
        'title', 'department_okr', 'owner', 'type',
        'current_value', 'target_value', 'unit', 'progress', 'status'
    )
    list_filter = (
        'status', 'type',
        'department_okr__department',
        'department_okr__company_okr__cycle'
    )
    search_fields = ('title', 'description', 'owner__username')
    readonly_fields = ('progress', 'created_at', 'updated_at')

    fieldsets = (
        (None, {
            'fields': ('department_okr', 'title', 'description')
        }),
        ('Measurement', {
            'fields': ('type', 'target_value', 'current_value', 'unit')
        }),
        ('Ownership', {
            'fields': ('owner',)
        }),
        ('Progress', {
            'fields': ('progress', 'status')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Initiative)
class InitiativeAdmin(admin.ModelAdmin):
    """Initiative admin configuration."""

    list_display = (
        'title', 'key_result', 'owner', 'status',
        'start_date', 'end_date', 'budget', 'actual_spend'
    )
    list_filter = (
        'status',
        'key_result__department_okr__department',
        'key_result__department_okr__company_okr__cycle'
    )
    search_fields = ('title', 'description', 'owner__username')
    readonly_fields = ('created_at', 'updated_at')

    fieldsets = (
        (None, {
            'fields': ('key_result', 'title', 'description')
        }),
        ('Ownership & Status', {
            'fields': ('owner', 'status')
        }),
        ('Dates', {
            'fields': ('start_date', 'end_date')
        }),
        ('Budget', {
            'fields': ('budget', 'actual_spend')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(StatusChangeLog)
class StatusChangeLogAdmin(admin.ModelAdmin):
    """StatusChangeLog admin configuration (read-only audit log)."""

    list_display = (
        'entity_type', 'entity_title', 'old_status', 'new_status',
        'changed_by', 'changed_at'
    )
    list_filter = ('entity_type', 'old_status', 'new_status', 'changed_by')
    search_fields = ('entity_title', 'notes', 'changed_by__username')
    readonly_fields = (
        'entity_type', 'entity_id', 'entity_title',
        'old_status', 'new_status', 'changed_by', 'changed_at', 'notes'
    )
    ordering = ('-changed_at',)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(ProgressUpdate)
class ProgressUpdateAdmin(admin.ModelAdmin):
    """ProgressUpdate admin configuration (read-only audit log)."""

    list_display = (
        'key_result', 'previous_value', 'new_value',
        'updated_by', 'updated_at'
    )
    list_filter = (
        'key_result__department_okr__department',
        'updated_by'
    )
    search_fields = (
        'key_result__title', 'comment', 'updated_by__username'
    )
    readonly_fields = (
        'key_result', 'previous_value', 'new_value',
        'updated_by', 'updated_at', 'comment'
    )
    ordering = ('-updated_at',)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
