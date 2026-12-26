from urllib.parse import urlsplit

from django.conf import settings
from django.http import HttpResponsePermanentRedirect


class CanonicalHostMiddleware:
    """301 www → the bare domain (the host in SITE_URL), so Google
    sees one origin. Other hosts (localhost, health checks) pass through; the
    *.onrender.com host is served with noindex."""

    def __init__(self, get_response):
        self.get_response = get_response
        self.canonical = urlsplit(settings.SITE_URL).hostname or ""

    def __call__(self, request):
        host = request.get_host().split(":")[0].lower()
        if self.canonical and host == f"www.{self.canonical}":
            return HttpResponsePermanentRedirect(f"{settings.SITE_URL}{request.get_full_path()}")
        response = self.get_response(request)
        if host.endswith(".onrender.com"):
            # Keep the Render preview host out of Google; only SITE_URL gets indexed.
            response["X-Robots-Tag"] = "noindex, nofollow"
        return response


class LanguageMiddleware:
    """Each request runs in the language of its page: /tr/… is Turkish, the admin is Turkish (the team's
    language), everything else English. Account pages set their own (see apps.growth.accounts._lang)."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        from django.utils import translation

        path = request.path
        request.lang = "tr" if path == "/tr" or path.startswith(("/tr/", "/admin/")) else "en"
        with translation.override(request.lang):
            return self.get_response(request)
