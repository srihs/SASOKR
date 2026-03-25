"""
Context processors for OKR dashboard.

Provides global context data for all templates, particularly for sidebar navigation.
"""

from okr_dashboard.models import Department, Cycle, FiscalYear


def okr_context(request):
    """
    Context processor that provides OKR-related data to all templates.

    Returns:
        dict: Context dictionary containing:
            - departments: All departments ordered by name
            - active_cycle: Current active cycle (if exists)
            - fiscal_years: All fiscal years
    """
    return {
        'departments': Department.objects.all().order_by('name'),
        'active_cycle': Cycle.objects.filter(is_active=True).first(),
        'fiscal_years': FiscalYear.objects.all(),
    }
