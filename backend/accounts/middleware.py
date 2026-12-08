
from django.contrib.auth.models import AnonymousUser
from accounts.models import ActiveUserSession


class SingleActiveSessionMiddleware:

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):

        if request.user.is_authenticated:
            session_key = request.session.session_key

            active_session = ActiveUserSession.objects.filter(
                user=request.user
            ).values_list("session_key", flat=True).first()

            if not session_key or active_session != session_key:
                request.session.flush()
                request.user = AnonymousUser()

        return self.get_response(request)
