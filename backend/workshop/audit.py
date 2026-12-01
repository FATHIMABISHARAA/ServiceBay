from .models import AuditLog


def record_audit_log(
    actor,
    action,
    description,
    target_type="",
    target_id="",
    metadata=None,
):
    return AuditLog.objects.create(
        actor=actor,
        action=action,
        description=description,
        target_type=target_type,
        target_id=str(target_id) if target_id else "",
        metadata=metadata or {},
    )