from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('accounts', '0003_backfill_employee_ids')]
    operations = [
        migrations.AlterField(
            model_name='user', name='employee_id',
            field=models.CharField(blank=True, default='', editable=False, max_length=50, unique=True),
        ),
    ]
