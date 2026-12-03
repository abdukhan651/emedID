from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('healthcare', '0005_add_emergency_access_field'),
    ]

    operations = [
        migrations.CreateModel(
            name='PrescriptionDispense',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('quantity_dispensed', models.PositiveIntegerField()),
                ('dispensed_by_name', models.CharField(max_length=100)),
                ('batch_number', models.CharField(max_length=100)),
                ('notes', models.TextField(blank=True)),
                ('dispensed_at', models.DateTimeField(auto_now_add=True)),
                ('dispensed_by', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='prescription_dispenses', to=settings.AUTH_USER_MODEL)),
                ('facility', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='prescription_dispenses', to='healthcare.healthcarefacility')),
                ('prescription', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='dispenses', to='healthcare.prescription')),
            ],
            options={
                'db_table': 'prescription_dispenses',
                'ordering': ['-dispensed_at', '-id'],
            },
        ),
        migrations.AddIndex(
            model_name='prescriptiondispense',
            index=models.Index(fields=['prescription', 'dispensed_at'], name='prescriptio_prescri_5bfed8_idx'),
        ),
        migrations.AddIndex(
            model_name='prescriptiondispense',
            index=models.Index(fields=['facility', 'dispensed_at'], name='prescriptio_facilit_c865ea_idx'),
        ),
        migrations.AddIndex(
            model_name='prescriptiondispense',
            index=models.Index(fields=['batch_number'], name='prescriptio_batch_n_b52b62_idx'),
        ),
        migrations.AddConstraint(
            model_name='prescriptiondispense',
            constraint=models.UniqueConstraint(fields=('prescription', 'facility', 'batch_number'), name='unique_prescription_facility_batch_dispense'),
        ),
    ]