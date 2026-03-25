"""Data migration to convert old role values to new role values."""

from django.db import migrations


def migrate_roles_forward(apps, schema_editor):
    """Convert department_lead -> department_head and viewer -> team_member."""
    User = apps.get_model('okr_dashboard', 'User')
    User.objects.filter(role='department_lead').update(role='department_head')
    User.objects.filter(role='viewer').update(role='team_member')


def migrate_roles_backward(apps, schema_editor):
    """Revert department_head -> department_lead and team_member -> viewer."""
    User = apps.get_model('okr_dashboard', 'User')
    User.objects.filter(role='department_head').update(role='department_lead')
    User.objects.filter(role='team_member').update(role='viewer')


class Migration(migrations.Migration):

    dependencies = [
        ('okr_dashboard', '0003_update_user_roles'),
    ]

    operations = [
        migrations.RunPython(migrate_roles_forward, migrate_roles_backward),
    ]
