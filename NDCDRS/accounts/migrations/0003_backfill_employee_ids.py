import re
from django.db import migrations


def backfill(apps, schema_editor):
    User = apps.get_model('accounts', 'User')
    nums = [int(m.group(1)) for e in User.objects.exclude(employee_id='').values_list('employee_id', flat=True)
            if (m := re.fullmatch(r'EMP-(\d+)', e))]
    n = max(nums) if nums else 0
    for u in User.objects.filter(employee_id='').order_by('id'):
        n += 1
        u.employee_id = f'EMP-{n:04d}'
        u.save(update_fields=['employee_id'])


class Migration(migrations.Migration):
    dependencies = [('accounts', '0002_user_department_user_employee_id')]
    operations = [migrations.RunPython(backfill, migrations.RunPython.noop)]
