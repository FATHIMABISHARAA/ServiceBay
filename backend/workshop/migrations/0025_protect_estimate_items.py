
from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("workshop", "0024_estimate_estimateitem"),
    ]

    operations = [
        migrations.RunSQL(
            sql="""
                CREATE OR REPLACE FUNCTION prevent_estimate_item_changes()
                RETURNS TRIGGER AS $$
                BEGIN
                    RAISE EXCEPTION
                        'Estimate items cannot be modified or deleted.';
                END;
                $$ LANGUAGE plpgsql;

                CREATE TRIGGER protect_estimate_items
                BEFORE UPDATE OR DELETE
                ON workshop_estimateitem
                FOR EACH ROW
                EXECUTE FUNCTION prevent_estimate_item_changes();
            """,
            reverse_sql="""
                DROP TRIGGER IF EXISTS protect_estimate_items
                ON workshop_estimateitem;

                DROP FUNCTION IF EXISTS prevent_estimate_item_changes();
            """,
        ),
    ]
