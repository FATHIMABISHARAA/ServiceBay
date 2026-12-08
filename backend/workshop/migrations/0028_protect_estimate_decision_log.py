
from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("workshop", "0027_estimatedecisionlog"),
    ]

    operations = [
        migrations.RunSQL(
            sql="""
                CREATE OR REPLACE FUNCTION prevent_estimate_decision_log_modification()
                RETURNS TRIGGER AS $$
                BEGIN
                    RAISE EXCEPTION
                        'Estimate decision logs cannot be modified or deleted.';
                END;
                $$ LANGUAGE plpgsql;

                CREATE TRIGGER prevent_estimate_decision_log_modification
                BEFORE UPDATE OR DELETE
                ON workshop_estimatedecisionlog
                FOR EACH ROW
                EXECUTE FUNCTION prevent_estimate_decision_log_modification();
            """,
            reverse_sql="""
                DROP TRIGGER IF EXISTS
                prevent_estimate_decision_log_modification
                ON workshop_estimatedecisionlog;

                DROP FUNCTION IF EXISTS
                prevent_estimate_decision_log_modification();
            """,
        ),
    ]
