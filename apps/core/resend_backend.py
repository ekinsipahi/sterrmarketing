"""Django email backend that sends through the Resend HTTP API.

Set in settings:
    EMAIL_BACKEND = "apps.core.resend_backend.ResendEmailBackend"
    RESEND_API_KEY = "re_..."
    DEFAULT_FROM_EMAIL = "Sterr Marketing <noreply@sterrmarketing.com>"
"""
from __future__ import annotations

import logging

import requests
from django.conf import settings
from django.core.mail.backends.base import BaseEmailBackend

logger = logging.getLogger(__name__)

RESEND_ENDPOINT = "https://api.resend.com/emails"


class MailRefused(RuntimeError):
    """Resend did not take an email. `bad_address`: it says that the recipient's address is not one. `for_all`: it would take
    no email of ours now, whoever it is for: our key (401), our domain (403), the quota, an outage of theirs. Too many emails in
    one second (429 too) is not that: somebody could bring it about."""

    def __init__(self, status, answer):
        super().__init__(f"Resend error {status}: {answer[:300]}")
        self.bad_address = status in (400, 422) and "`to`" in answer   # "Invalid `to` field. The email address needs ..."
        self.for_all = (status in (401, 403) or status >= 500 or status == 429 and "quota" in answer
                        or "`from`" in answer or "API key" in answer)


class ResendEmailBackend(BaseEmailBackend):
    def __init__(self, fail_silently=False, **kwargs):
        super().__init__(fail_silently=fail_silently, **kwargs)
        self.api_key = getattr(settings, "RESEND_API_KEY", "")

    def send_messages(self, email_messages):
        if not email_messages:
            return 0
        if not self.api_key:
            logger.warning("RESEND_API_KEY not set; skipping %d email(s)", len(email_messages))
            if not self.fail_silently:
                raise RuntimeError("RESEND_API_KEY is not configured.")
            return 0

        sent = 0
        for message in email_messages:
            payload = {
                "from": message.from_email or settings.DEFAULT_FROM_EMAIL,
                "to": list(message.to),
                "subject": message.subject,
                "text": message.body,
            }
            if message.cc:
                payload["cc"] = list(message.cc)
            if message.bcc:
                payload["bcc"] = list(message.bcc)
            if message.reply_to:
                payload["reply_to"] = list(message.reply_to)
            # Pick up an HTML alternative if present (EmailMultiAlternatives).
            for content, mimetype in getattr(message, "alternatives", []) or []:
                if mimetype == "text/html":
                    payload["html"] = content
                    break

            headers = {"Authorization": f"Bearer {self.api_key}"}
            once = (message.extra_headers or {}).get("Idempotency-Key")
            if once:
                headers["Idempotency-Key"] = once
            try:
                resp = requests.post(RESEND_ENDPOINT, json=payload, headers=headers, timeout=20)
                # 409 for a named email: Resend already has one of this name (its text may differ by an hour).
                if resp.status_code >= 400 and not (once and resp.status_code == 409):
                    raise MailRefused(resp.status_code, resp.text)
                sent += 1
            except Exception:
                logger.exception("Resend send failed")
                if not self.fail_silently:
                    raise
        return sent
