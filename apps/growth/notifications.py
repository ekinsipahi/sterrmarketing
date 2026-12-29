"""Emails for the packages and accounts: Turkish notes to the team, English for the
customer whatever language the page was in. Only the two emails of the sign-up page follow its language: the
visitor is on that page, waiting for them. Failures are logged, never raised. {audience},
{one}, {profile}, {acct} and {joins} are the platform's words (followers, or subscribers on YouTube)."""
import logging
import math

from django.conf import settings
from django.core.mail import EmailMessage
from django.urls import reverse
from django.utils import formats, timezone, translation

from . import plan
from .constants import PROFILE_URL

logger = logging.getLogger(__name__)

PAID_SUBJECT = "Your campaign has started: {package} for {who} on {platform}"
PAID_BODY = (
    "Thanks for starting the {package} package for {who} on {platform}. We've received your "
    "payment of ${amount}, and your campaign has started.\n\n"
    "From today we show your {profile} to real people every day and ask them to {joins}. "
    "Each of them decides. Your package is spread over every 30 days; a typical month brings {followers} new {audience}. "
    "Likes and comments come along with the {audience}, usually in similar numbers. Every {one} is a real person, so every "
    "month is a little different, and nothing arrives instantly: instant {audience} are bots.\n\n"
    "You'll see your numbers in your account. We will never ask for your {platform} password; keep your {acct} public "
    "while the package runs.\n\n"
    "Billed monthly: the next payment is on {renews}. We'll email you 3 days before every renewal. Cancel any "
    "time in your account; canceling stops the next payment and the month you've paid for runs to its end "
    "(it isn't refunded).\n\n"
    "Your account: {account}\n\n"
    "{access}"
    "Questions? Message us on WhatsApp: {whatsapp}"
    "\n\nGrowth may fall below the monthly target. Any verified shortfall for paid periods is recorded and "
    "completed at no extra charge, in addition to later months' normal growth. This obligation remains even "
    "if you cancel your subscription or remove your Stripe payment method; no new subscription or payment "
    "is needed. Removing a payment method alone does not cancel your subscription. Your {profile} must remain "
    "public and accessible for completion. Mandatory consumer and payment dispute rights remain unchanged."
)
PAYMENT_FAILED_SUBJECT = "We couldn't take your payment, so your campaign is paused"
PAYMENT_FAILED_BODY = (
    "Hi,\n\nYour monthly payment of ${amount} for the {package} package for {who} on {platform} didn't go "
    "through, so we've paused your campaign.\n\n"
    "Update your card in your account (Manage billing) and the campaign starts again as soon as the payment "
    "goes through: {account}\n\n"
    "Questions? Message us on WhatsApp: {whatsapp}"
)
PAYMENT_RECOVERED_SUBJECT = "Payment received: your campaign is running again"
PAYMENT_RECOVERED_BODY = (
    "Hi,\n\nWe've received your payment for the {package} package for {who} on {platform}, and your campaign "
    "is running again. The next payment is on {renews}.\n\n"
    "Your account: {account}\n\n"
    "Questions? Message us on WhatsApp: {whatsapp}"
)
REMINDER_SUBJECT = "Your {package} package renews in {days} ({renews})"
REMINDER_BODY = (
    "Hi,\n\nA reminder: your {package} package for {who} on {platform} renews automatically on {renews}, "
    "and ${amount} will be charged to the card on file. There's nothing you need to do.\n\n"
    "Your account: {account}\n\n"
    "Questions? Message us on WhatsApp: {whatsapp}\n\n"
    "Sterr Marketing\n\n"
    "--\n"
    "You can manage or cancel your subscription any time in your account."
)
# The last day before the renewal (last_day.py). {when} is "tomorrow", or "in 5 hours" when it goes out late. We do not
# know the customer's time zone, so the day stands with its hour in UTC and never in the subject.
LAST_DAY_SUBJECT = "Your {package} package renews {when}"
LAST_DAY_BODY = (
    "Hi,\n\nYour {package} package for {who} on {platform} renews {when}: on {renews} at {hour} UTC, less than "
    "24 hours from now. ${amount} will then be charged to the card on file.\n\n"
    "If you want to continue, there's nothing you need to do.\n\n"
    "If you'd like to cancel, sign in to your account here before that time: {account}\n"
    "Your package then stops at the end of the month you've already paid for, and no further payment is taken.\n\n"
    "Questions? Message us on WhatsApp: {whatsapp}\n\n"
    "Sterr Marketing"
)
CANCELED_SUBJECT = "Cancellation confirmed: {package} for {who}"
CANCELED_BODY = (
    "Hi,\n\nWe've canceled the renewal of your {package} package for {who} on {platform}. "
    "No further payments will be taken.\n\n"
    "Your package keeps running until {renews}. Changed your mind? You can keep it from your account "
    "before then: {account}\n\n"
    "Any verified outstanding {one} balance for paid periods remains due after cancellation. "
    "We complete it at no extra charge without a new subscription or payment, while your {profile} remains "
    "public and accessible.\n\n"
    "Questions? Message us on WhatsApp: {whatsapp}"
)
# Paid, but the username typed on the payment page could not be read: the welcome asks for it first.
NO_HANDLE_SUBJECT = "Payment received. One thing left: your {platform} username"
NO_HANDLE_BODY = (
    "Thanks for starting the {package} package. We've received your payment of ${amount}.\n\n"
    "One thing is missing before your campaign can start: your {platform} username. We couldn't read one from "
    "what was typed on the payment page. Add it in your account and the promotion starts:\n{account}\n\n"
    "Only the username. We will never ask for your {platform} password.\n\n"
    "{access}"
    "Billed monthly: the next payment is on {renews}. Cancel any time in your account; canceling stops the next "
    "payment and the month you've paid for runs to its end (it isn't refunded).\n\n"
    "Questions? Message us on WhatsApp: {whatsapp}"
)
RESET_SUBJECT = "Reset your password"
RESET_BODY = (
    "Hi,\n\nUse this link to set a new password for your Sterr Marketing account. It works for 3 days:\n\n{link}\n\n"
    "If you didn't ask for this, you can ignore this email; your password stays the same."
)

# The sign-up page. The code goes to an address nobody has an account with yet, and to a customer who confirms the address
# of an account made at checkout. An address that has an account gets the second email instead; the page looks the same.
CODE_SUBJECT = {"en": "{code} is your Sterr Marketing code", "tr": "Sterr Marketing kodunuz: {code}"}
CODE_BODY = {
    "en": ("Hi,\n\nYour code is {code}\n\nType it on the page that asked for it. It works for {minutes} minutes.\n\n"
           "If you didn't ask for this, you can ignore this email: without the code nobody can use your address here.\n\n"
           "Sterr Marketing\n{site}"),
    "tr": ("Merhaba,\n\nKodunuz: {code}\n\nKodu isteyen sayfaya yazın. Kod {minutes} dakika geçerlidir.\n\n"
           "Bunu siz istemediyseniz bu e-postayı görmezden gelebilirsiniz: kod olmadan kimse adresinizi burada kullanamaz.\n\n"
           "Sterr Marketing\n{site}"),
}
KNOWN_SUBJECT = {"en": "Sign in to your Sterr Marketing account", "tr": "Sterr Marketing hesabınıza giriş yapın"}
KNOWN_BODY = {
    "en": ("Hi,\n\nThis address was just typed on our page for opening an account. There is already an account with it, "
           "so there is no code to type: sign in instead.\n\nSign in: {login}\n\n"
           "If you forgot your password or never chose one, choose a new one here. The link works for 3 days:\n{link}\n\n"
           "If it wasn't you, you can ignore this email. Nothing has changed.\n\nSterr Marketing\n{site}"),
    "tr": ("Merhaba,\n\nBu adres az önce hesap açma sayfamıza yazıldı. Bu adresle zaten bir hesap var; bu yüzden yazılacak "
           "bir kod yok, giriş yapmanız yeterli.\n\nGiriş yapın: {login}\n\n"
           "Şifrenizi unuttuysanız ya da hiç belirlemediyseniz buradan yenisini belirleyin. Bağlantı 3 gün geçerlidir:\n{link}\n\n"
           "Bunu yapan siz değilseniz bu e-postayı görmezden gelebilirsiniz. Hiçbir şey değişmedi.\n\nSterr Marketing\n{site}"),
}


def _fill(text, **values):
    for key, value in values.items():
        text = text.replace("{" + key + "}", str(value))
    return text


class MailResult:
    """Truthy when sent; `error` says why not (shown in the admin). `bad_address`: the mail service says that the
    recipient's address is not one; any other failure is ours. `for_all`: no email of ours goes out at the moment,
    whoever it is for (no key, a domain that is not verified, a used-up quota, no answer)."""

    def __init__(self, ok, error="", bad_address=False, for_all=False):
        self.ok, self.error, self.bad_address, self.for_all = ok, error, bad_address, for_all

    def __bool__(self):
        return self.ok


def _send(subject, body, to, reply_to=None, once=""):
    """`once`: a name for this very email. If the mail service took it but its answer got lost, trying again
    with the same name does not send it twice (it remembers the name for 24 hours)."""
    if not to:
        logger.warning("Growth email skipped, no recipient: %s", subject)
        return MailResult(False, "Alıcı yok (LEAD_NOTIFY_EMAILS boş)")
    try:
        EmailMessage(subject=subject, body=body, from_email=settings.DEFAULT_FROM_EMAIL, to=to,
                     reply_to=reply_to, headers={"Idempotency-Key": once} if once else None).send(fail_silently=False)
    except Exception as exc:
        logger.exception("Growth email failed: %s", subject)
        return MailResult(False, str(exc)[:500], bad_address=getattr(exc, "bad_address", False), for_all=getattr(exc, "for_all", True))
    if "console" in settings.EMAIL_BACKEND:
        return MailResult(False, "RESEND_API_KEY yok: e-posta sadece loga yazıldı", for_all=True)
    return MailResult(True)


def _date(value):
    with translation.override("en"):
        return formats.date_format(value, "F j, Y")


JOINS = {"followers": "follow you, like your latest post and leave a comment",
         "subscribers": "subscribe, watch your latest video, like it and leave a comment"}


def _values(sub):
    w = sub.words
    return {"platform": sub.platform_name, "handle": sub.handle, "who": f"@{sub.handle}" if sub.handle else "your account",
            "location": sub.location, "amount": f"{sub.amount:.2f}",
            "package": sub.get_plan_display(),
            "audience": w["audience"], "one": w["one"], "profile": w["profile"], "acct": w["account"], "joins": JOINS[w["audience"]],
            "followers": "{:,}-{:,}".format(*plan.PLAN_BY_KEY[sub.plan]["followers"]),
            "renews": _date(sub.current_period_end) if sub.current_period_end else "the same day next month",
            "account": f"{settings.SITE_URL}{reverse('growth:account')}?lang={sub.lang}",
            "whatsapp": settings.WHATSAPP_DISPLAY}


TEAM_TITLES = {
    "paid": "Yeni {platform} influencer paketi (ödendi)",
    "handle_added": "{platform} influencer paketi: kullanıcı adı eklendi (kampanya açılabilir)",
    "renewed": "{platform} influencer paketi yenilendi (ödendi)",
    "payment_failed": "{platform} influencer paketi ödemesi alınamadı (kampanya duraklatıldı)",
    "payment_recovered": "{platform} influencer paketi ödemesi alındı (kampanya yeniden başladı)",
    "cancel_requested": "{platform} influencer paketi iptal talebi (dönem sonunda biter)",
    "resumed": "{platform} influencer paketi iptali geri alındı",
    "canceled": "{platform} influencer paketi iptal edildi",
    "dispute": "DİKKAT: {platform} influencer paketi ödemesine itiraz (dispute) açıldı",
    "dispute_closed": "{platform} influencer paketi itirazı sonuçlandı",
}
CANCEL_SOURCES = {"account": "müşteri hesap panelinden",
                  "stripe": "Stripe müşteri portalından veya Stripe panelinden"}


def _phone(phone):
    """The number with a WhatsApp link when it has a country code."""
    if not phone:
        return "-"
    return f"{phone}  (https://wa.me/{phone.lstrip('+')})" if phone.startswith("+") else phone


def notify_team(sub, event, amount=None, extra=""):
    """event: 'paid' (first payment confirmed by Stripe), 'handle_added' (the customer gave the username
    a paid package was missing), 'renewed' (a monthly payment), 'cancel_requested' (no renewal, runs to the period end),
    'resumed' (that cancel taken back), 'canceled' (ended), 'dispute' / 'dispute_closed'
    (a chargeback; `extra` carries its details). Nothing is sent before a payment."""
    title = TEAM_TITLES[event].replace("{platform}", sub.platform_name)
    paid = f"${int(amount) / 100:.2f}" if amount is not None else f"${sub.amount:.2f}"
    period = f"{sub.current_period_end:%d.%m.%Y}" if sub.current_period_end else "-"
    account = (f"{sub.platform_name}: @{sub.handle}  ({PROFILE_URL[sub.platform].format(sub.handle)})" if sub.handle else
               f"{sub.platform_name}: KULLANICI ADI EKSİK. Stripe'ta yazılan okunamadı; müşteri panelinde ve e-postasında isteniyor.")
    canceled = ""
    if event == "cancel_requested" and sub.cancel_requested_at:
        canceled = f"İptal: {sub.cancel_requested_at:%d.%m.%Y %H:%M} UTC, {CANCEL_SOURCES.get(sub.cancel_source, '-')}\n"
    body = (
        f"{title}\n"
        f"Site: {settings.TEAM_MAIL_SITE} (bu paket Sterr Marketing sitesinden geldi)\n\n"
        f"Paket: {sub.get_plan_display()} · {paid} / ay\n"
        f"{account}\n"
        f"Telefon: {_phone(sub.phone)}\n"
        f"E-posta: {sub.email}\n"
        f"{'Bitiş' if sub.cancel_at_period_end or event == 'canceled' else 'Sonraki ödeme'}: {period}\n"
        f"{canceled}"
        f"{extra}"
        f"Dil: {sub.lang}\n"
        f"Kaynak: {sub.source_page or '-'} {sub.utm_source or ''}\n\n"
        f"Admin: {settings.SITE_URL}/admin/growth/agencysubscription/{sub.pk}/change/\n"
    )
    to = list(dict.fromkeys([*settings.LEAD_NOTIFY_EMAILS, *settings.GROWTH_NOTIFY_EMAILS]))
    return _send(f"[{settings.TEAM_MAIL_SITE}] {title}: {'@' + sub.handle if sub.handle else sub.email}", body, to,
                 reply_to=[sub.email])


def confirm_payment(sub, set_password_link=""):
    """The welcome after the first payment. An account made at checkout has no password yet: the email
    carries the link to set one (the buyer is already signed in on the device they paid from)."""
    v = _values(sub)
    v["access"] = (f"Your account here is under this email address. Choose a password for it "
                   f"(the link works for 3 days):\n{set_password_link}\n\n") if set_password_link else ""
    subject, body = (PAID_SUBJECT, PAID_BODY) if sub.handle else (NO_HANDLE_SUBJECT, NO_HANDLE_BODY)
    return _send(_fill(subject, **v), _fill(body, **v), [sub.email])


def remind_renewal(sub):
    v = _values(sub)
    days = max(1, math.ceil((sub.current_period_end - timezone.now()).total_seconds() / 86400))
    v["days"] = "1 day" if days == 1 else f"{days} days"
    return _send(_fill(REMINDER_SUBJECT, **v), _fill(REMINDER_BODY, **v), [sub.email])


def remind_last_day(sub):
    v, end = _values(sub), sub.current_period_end
    hours = int((end - timezone.now()).total_seconds() // 3600)
    v["when"] = "tomorrow" if hours >= 20 else f"in {hours} hours" if hours > 1 else "in an hour" if hours else "within the hour"
    v["hour"] = f"{end:%H:%M}"
    return _send(_fill(LAST_DAY_SUBJECT, **v), _fill(LAST_DAY_BODY, **v), [sub.email], once=f"last-day-{sub.pk}-{end:%Y%m%d%H%M}")


def payment_notice(sub, event):
    """event: 'payment_failed' (campaign paused) or 'payment_recovered' (running again)."""
    subject, body = ((PAYMENT_FAILED_SUBJECT, PAYMENT_FAILED_BODY) if event == "payment_failed"
                     else (PAYMENT_RECOVERED_SUBJECT, PAYMENT_RECOVERED_BODY))
    v = _values(sub)
    return _send(_fill(subject, **v), _fill(body, **v), [sub.email])


def confirm_cancel(sub):
    v = _values(sub)
    return _send(_fill(CANCELED_SUBJECT, **v), _fill(CANCELED_BODY, **v), [sub.email])


def send_password_reset(email, link):
    return _send(RESET_SUBJECT, _fill(RESET_BODY, link=link), [email])


def send_code(email, code, minutes, lang):
    """The six digits that confirm an address."""
    v = {"code": code, "minutes": minutes, "site": settings.SITE_URL}
    return _send(_fill(CODE_SUBJECT[lang], **v), _fill(CODE_BODY[lang], **v), [email])


def send_known(email, login, link, lang):
    """To an address that was typed on the sign-up page and has an account already: how to get into it."""
    return _send(KNOWN_SUBJECT[lang], _fill(KNOWN_BODY[lang], login=login, link=link, site=settings.SITE_URL), [email])


def _alert(title, body):
    to = list(dict.fromkeys([*settings.LEAD_NOTIFY_EMAILS, *settings.GROWTH_NOTIFY_EMAILS]))
    return _send(f"[{settings.TEAM_MAIL_SITE}] DİKKAT: {title}", f"{title}\nSite: {settings.TEAM_MAIL_SITE}\n\n{body}", to)


def alert_refused_cards(email, refused, customer, closed):
    """The team, once: an account had its cards refused again and again. `closed`: how many of its payment pages were
    open and are closed now."""
    return _alert(f"{refused} kart denemesi reddedildi{', ödeme sayfası kapatıldı' if closed else ''}", (
        f"Hesap: {email or '-'}\nReddedilen kart: son 24 saatte {refused}\n\n"
        f"{'Açık ödeme sayfası kapatıldı; bu' if closed else 'Bu'} hesaba 24 saat yeni ödeme sayfası ve Stripe'ın kart sayfası açılmaz. Gerçek bir müşteriyse WhatsApp'tan "
        "yazabilir, ödemeyi Stripe panelinden bağlantıyla alabilirsiniz. Tanımadığınız biriyse yapacak bir şey yok.\n\n"
        f"Stripe: https://dashboard.stripe.com/customers/{customer}\n"))


def alert_busy(pages):
    """The team, once an hour: the whole site opened as many payment pages as it may in an hour."""
    return _alert("ödeme sayfaları bir saatliğine durdu", (
        f"Son bir saatte bütün sitede {pages} ödeme sayfası açıldı ve ödenmedi. Yenileri bir saat içinde kendiliğinden yeniden açılır. "
        "O zamana kadar daha önce ödeme yapmış müşteriler sipariş verebilir; yeni gelenlere sayfa WhatsApp numaramızı gösterir.\n\n"
        "Olağan bir saatte bu kadar sayfa açılmaz: kart deneyen botlar olabilir. Stripe'ta son ödemelere bakın: "
        "https://dashboard.stripe.com/payments\n"
        f"Gerçek bir yoğunluksa Render'da Environment altına PAYMENT_PAGES_AN_HOUR ekleyip sayıyı yükseltin (şu an {pages}).\n"))


def alert_no_bot_check(ours):
    """The team, once an hour: Cloudflare can't be asked whether a press is a person's, so nobody gets to a payment. `ours`:
    because it doesn't take our secret."""
    why = ("Cloudflare gizli anahtarımızı kabul etmiyor: Render'da Environment altındaki TURNSTILE_SECRET_KEY yanlış. "
           "Doğrusu Cloudflare'de Turnstile altında, bu sitenin widget'ındadır." if ours else
           "Cloudflare cevap vermiyor. Çoğu zaman kendiliğinden düzelir; durumu: https://www.cloudflarestatus.com")
    return _alert("güvenlik kontrolü yapılamıyor, ödeme sayfası açılmıyor", (
        f"{why}\n\nBu sürede kimse ödeme sayfasına gidemez ve e-postayla hesap açamaz; sayfalar biraz sonra yeniden "
        "denemeyi ya da WhatsApp'tan yazmayı söyler. Müşteriler hesaplarına girebilir.\n"))


def alert_codes_stopped(mails):
    """The team, once an hour: the sign-up sent as many emails to addresses nobody has confirmed as it may in an hour."""
    return _alert("kayıt kodları bir saatliğine durdu", (
        f"Son bir saatte henüz doğrulanmamış adreslere {mails} kayıt e-postası gönderildi. Yenileri bir saat içinde kendiliğinden yeniden gider. "
        "O zamana kadar e-postayla yeni hesap açılamaz; kayıt sayfası bu sırada "
        f"{'Google ile girişi ve ' if settings.GOOGLE_OAUTH_CLIENT_ID else ''}WhatsApp numaramızı gösterir.\n\n"
        "Olağan bir saatte bu kadar kayıt olmaz: botlar olabilir.\n"))
