from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("workshop", "0022_consentlog"),
    ]

    operations = [
        migrations.RunSQL(
            sql="""
                CREATE OR REPLACE FUNCTION prevent_consentlog_changes()
                RETURNS TRIGGER AS $$
                BEGIN
                    RAISE EXCEPTION
                        'Consent logs cannot be modified or deleted.';
                END;
                $$ LANGUAGE plpgsql;

                CREATE TRIGGER consentlog_immutable_trigger
                BEFORE UPDATE OR DELETE
                ON workshop_consentlog
                FOR EACH ROW
                EXECUTE FUNCTION prevent_consentlog_changes();
            """,
            reverse_sql="""
                DROP TRIGGER IF EXISTS consentlog_immutable_trigger
                ON workshop_consentlog;

                DROP FUNCTION IF EXISTS prevent_consentlog_changes();
            """,
        ),
    ]