from django.contrib import admin

from .models import Lead


@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    list_display = ("pk", "name", "business", "plan", "paid", "amount", "phone", "email", "status", "lang", "created_at")
    list_filter = ("paid", "status", "plan", "lang")
    search_fields = ("name", "business", "email", "phone")
    readonly_fields = ("paid", "amount", "stripe_subscription_id", "stripe_checkout_session_id", "source_page", "ip",
                       "notified", "created_at")
