
from django.db import migrations, models


def clear_reconsent_placeholder_decisions(apps, schema_editor):
    ConsentLog = apps.get_model("workshop", "ConsentLog")

    ConsentLog.objects.filter(
        event_type="RECONSENT_REQUIRED",
        decision="APPROVED",
    ).update(decision=None)


def restore_reconsent_placeholder_decisions(apps, schema_editor):
    ConsentLog = apps.get_model("workshop", "ConsentLog")

    ConsentLog.objects.filter(
        event_type="RECONSENT_REQUIRED",
        decision__isnull=True,
    ).update(decision="APPROVED")


class Migration(migrations.Migration):

    dependencies = [
        ("workshop", "0033_consentlog_event_type"),
    ]

    operations = [
        migrations.AlterField(
            model_name="consentlog",
            name="decision",
            field=models.CharField(
                blank=True,
                choices=[
                    ("APPROVED", "Approved"),
                    ("DECLINED", "Declined"),
                    ("DEFERRED", "Deferred"),
                ],
                max_length=20,
                null=True,
            ),
        ),
        migrations.RunPython(
            clear_reconsent_placeholder_decisions,
            restore_reconsent_placeholder_decisions,
        ),
    ]
