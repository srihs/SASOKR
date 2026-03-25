"""Migration to remove cycle ForeignKey from CompanyOKR and replace it with
a direct ForeignKey to FiscalYear.

Company OKRs span the entire financial year, not individual cycles. This
migration:
1. Adds a nullable fiscal_year FK to CompanyOKR
2. Populates fiscal_year from each row's existing cycle.fiscal_year
3. Removes the old cycle FK
4. Makes fiscal_year non-nullable
"""

import django.db.models.deletion
from django.db import migrations, models


def populate_fiscal_year_from_cycle(apps, schema_editor):
    """Copy fiscal_year from cycle for all existing CompanyOKR rows."""
    CompanyOKR = apps.get_model('okr_dashboard', 'CompanyOKR')
    for okr in CompanyOKR.objects.select_related('cycle').all():
        if okr.cycle_id:
            okr.fiscal_year_id = okr.cycle.fiscal_year_id
            okr.save(update_fields=['fiscal_year_id'])


def reverse_populate(apps, schema_editor):
    """Reverse: set cycle from fiscal_year (picks the first cycle in that FY)."""
    CompanyOKR = apps.get_model('okr_dashboard', 'CompanyOKR')
    Cycle = apps.get_model('okr_dashboard', 'Cycle')
    for okr in CompanyOKR.objects.all():
        if okr.fiscal_year_id:
            cycle = Cycle.objects.filter(
                fiscal_year_id=okr.fiscal_year_id
            ).first()
            if cycle:
                okr.cycle_id = cycle.id
                okr.save(update_fields=['cycle_id'])


class Migration(migrations.Migration):

    dependencies = [
        ('okr_dashboard', '0004_migrate_existing_roles'),
    ]

    operations = [
        # Step 1: Add fiscal_year as nullable
        migrations.AddField(
            model_name='companyokr',
            name='fiscal_year',
            field=models.ForeignKey(
                blank=True,
                help_text='The fiscal year this company OKR belongs to',
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name='company_okrs',
                to='okr_dashboard.fiscalyear',
            ),
        ),
        # Step 2: Populate fiscal_year from cycle.fiscal_year
        migrations.RunPython(
            populate_fiscal_year_from_cycle,
            reverse_populate,
        ),
        # Step 3: Remove cycle FK
        migrations.RemoveField(
            model_name='companyokr',
            name='cycle',
        ),
        # Step 4: Make fiscal_year non-nullable
        migrations.AlterField(
            model_name='companyokr',
            name='fiscal_year',
            field=models.ForeignKey(
                help_text='The fiscal year this company OKR belongs to',
                on_delete=django.db.models.deletion.CASCADE,
                related_name='company_okrs',
                to='okr_dashboard.fiscalyear',
            ),
        ),
        # Step 5: Update ordering
        migrations.AlterModelOptions(
            name='companyokr',
            options={
                'ordering': ['-fiscal_year__year', 'title'],
                'verbose_name': 'Company OKR',
                'verbose_name_plural': 'Company OKRs',
            },
        ),
    ]
