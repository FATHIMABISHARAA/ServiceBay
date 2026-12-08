
from django.contrib.auth import user_logged_in, user_logged_out
from django.dispatch import receiver
from django.contrib.sessions.models import Session
from django.db import transaction
from django.utils import timezone

from accounts.models import ActiveUserSession


@receiver(user_logged_in)
def enforce_single_active_session(sender, request, user, **kwargs):
    current_session_key = request.session.session_key

    if not current_session_key:
        return

    with transaction.atomic():
        active_record, _ = (
            ActiveUserSession.objects
            .select_for_update()
            .get_or_create(user=user)
        )

        previous_session_key = active_record.session_key

        if previous_session_key != current_session_key:
            if previous_session_key:
                Session.objects.filter(
                    session_key=previous_session_key
                ).delete()

            active_record.session_key = current_session_key
            active_record.save(update_fields=["session_key", "updated_at"])


@receiver(user_logged_out)
def clear_active_session(sender, request, user, **kwargs):
    if not user or not request:
        return

    current_session_key = request.session.session_key

    if not current_session_key:
        return

    ActiveUserSession.objects.filter(
        user=user,
        session_key=current_session_key,
    ).delete()
