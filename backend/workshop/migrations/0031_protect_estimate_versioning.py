
from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("workshop", "0030_estimate_version_alter_estimate_status_and_more"),
    ]

    operations = [
        migrations.RunSQL(
            sql="""
                CREATE OR REPLACE FUNCTION protect_estimate_header()
                RETURNS TRIGGER AS $$
                BEGIN
                    IF (
                        NEW.id IS DISTINCT FROM OLD.id
                        OR NEW.estimate_number IS DISTINCT FROM OLD.estimate_number
                        OR NEW.version IS DISTINCT FROM OLD.version
                        OR NEW.job_card_id IS DISTINCT FROM OLD.job_card_id
                        OR NEW.public_token IS DISTINCT FROM OLD.public_token
                        OR NEW.subtotal IS DISTINCT FROM OLD.subtotal
                        OR NEW.discount_total IS DISTINCT FROM OLD.discount_total
                        OR NEW.tax_total IS DISTINCT FROM OLD.tax_total
                        OR NEW.grand_total IS DISTINCT FROM OLD.grand_total
                        OR NEW.created_by_id IS DISTINCT FROM OLD.created_by_id
                        OR NEW.created_at IS DISTINCT FROM OLD.created_at
                    ) THEN
                        RAISE EXCEPTION
                            'Protected estimate fields cannot be modified.';
                    END IF;

                    IF NEW.status IS DISTINCT FROM OLD.status THEN
                        IF NOT (
                            (OLD.status = 'DRAFT' AND NEW.status IN ('SENT', 'SUPERSEDED'))
                            OR
                            (OLD.status = 'SENT' AND NEW.status IN ('APPROVED', 'DECLINED', 'SUPERSEDED'))
                            OR
                            (OLD.status IN ('APPROVED', 'DECLINED') AND NEW.status = 'SUPERSEDED')
                        ) THEN
                            RAISE EXCEPTION
                                'Invalid estimate status transition.';
                        END IF;
                    END IF;

                    RETURN NEW;
                END;
                $$ LANGUAGE plpgsql;
            """,
            reverse_sql="""
                CREATE OR REPLACE FUNCTION protect_estimate_header()
                RETURNS TRIGGER AS $$
                BEGIN
                    IF (
                        NEW.id IS DISTINCT FROM OLD.id
                        OR NEW.estimate_number IS DISTINCT FROM OLD.estimate_number
                        OR NEW.job_card_id IS DISTINCT FROM OLD.job_card_id
                        OR NEW.public_token IS DISTINCT FROM OLD.public_token
                        OR NEW.subtotal IS DISTINCT FROM OLD.subtotal
                        OR NEW.discount_total IS DISTINCT FROM OLD.discount_total
                        OR NEW.tax_total IS DISTINCT FROM OLD.tax_total
                        OR NEW.grand_total IS DISTINCT FROM OLD.grand_total
                        OR NEW.created_by_id IS DISTINCT FROM OLD.created_by_id
                        OR NEW.created_at IS DISTINCT FROM OLD.created_at
                    ) THEN
                        RAISE EXCEPTION
                            'Protected estimate fields cannot be modified.';
                    END IF;

                    IF NEW.status IS DISTINCT FROM OLD.status THEN
                        IF NOT (
                            (OLD.status = 'DRAFT' AND NEW.status = 'SENT')
                            OR
                            (OLD.status = 'SENT' AND NEW.status IN ('APPROVED', 'DECLINED'))
                        ) THEN
                            RAISE EXCEPTION
                                'Invalid estimate status transition.';
                        END IF;
                    END IF;

                    RETURN NEW;
                END;
                $$ LANGUAGE plpgsql;
            """,
        ),
    ]
