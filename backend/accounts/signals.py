
from django.contrib.auth import user_logged_in
from django.dispatch import receiver

from django.contrib.sessions.models import Session
from django.utils import timezone


@receiver(user_logged_in)
def invalidate_previous_sessions(sender, request, user, **kwargs):

    current_session_key = request.session.session_key

    sessions = Session.objects.filter(
        expire_date__gt=timezone.now()
    )

    for session in sessions:

        if session.session_key == current_session_key:
            continue

        session_data = session.get_decoded()

        if session_data.get("_auth_user_id") == str(user.pk):
            session.delete()
