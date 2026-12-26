from django.db import models


class Lead(models.Model):
    """Someone who wrote to us through the contact form, or paid for a website + customer acquisition plan."""

    STATUS = [("new", "Yeni"), ("contacted", "Görüşüldü"), ("won", "Müşteri oldu"), ("lost", "Olmadı")]

    name = models.CharField("Ad", max_length=100)
    email = models.EmailField("E-posta", blank=True)
    phone = models.CharField("Telefon", max_length=40, blank=True)
    business = models.CharField("İşletme", max_length=120, blank=True)
    message = models.TextField("Mesaj", blank=True)
    plan = models.CharField("Plan", max_length=20, blank=True)
    lang = models.CharField("Dil", max_length=5, default="en")
    paid = models.BooleanField("Stripe ile ödendi", default=False)
    amount = models.CharField("Tutar", max_length=30, blank=True)
    stripe_subscription_id = models.CharField(max_length=64, blank=True)
    stripe_customer_id = models.CharField(max_length=64, blank=True)
    stripe_checkout_session_id = models.CharField(max_length=128, blank=True, db_index=True)
    status = models.CharField("Durum", max_length=12, choices=STATUS, default="new")
    note = models.TextField("Not", blank=True)
    source_page = models.CharField(max_length=300, blank=True)
    ip = models.GenericIPAddressField(null=True, blank=True)
    notified = models.BooleanField("Bildirim gönderildi", default=False)
    created_at = models.DateTimeField("Oluşturuldu", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Mesaj / web sitesi planı"
        verbose_name_plural = "Mesajlar / web sitesi planları"

    def __str__(self):
        return f"#{self.pk} {self.name} {self.business} {'(ödendi)' if self.paid else ''}".strip()
