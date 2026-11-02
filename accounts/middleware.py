"""Record when a logged-in user was last active.

We throttle writes to at most once per minute so every request does not
hit the database. This is the simplest possible "last_seen" tracker.
"""

from datetime import timedelta

from django.utils import timezone


class LastSeenMiddleware:
    THROTTLE = timedelta(minutes=1)

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = getattr(request, "user", None)
        if user is not None and user.is_authenticated:
            now = timezone.now()
            last = user.last_seen_at
            if last is None or now - last > self.THROTTLE:
                # update_fields keeps this to a tiny single-column UPDATE.
                user.last_seen_at = now
                user.save(update_fields=["last_seen_at"])
        return self.get_response(request)
