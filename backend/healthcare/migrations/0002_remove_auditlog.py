# Generated manually to remove AuditLog model from healthcare app

from django.db import migrations

class Migration(migrations.Migration):

    dependencies = [
        ('healthcare', '0001_initial'),
    ]

    operations = [
        migrations.DeleteModel(
            name='AuditLog',
        ),
    ] 