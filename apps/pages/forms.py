from django import forms
from django.core.exceptions import ValidationError
from django.core.validators import validate_email

from .webplans import KEYS


class ContactForm(forms.Form):
    """The only form on the site: a name, one way to answer, and (optionally) what it is about. Everything
    that used to be an enquiry form is a link to this one, or to WhatsApp."""

    name = forms.CharField(max_length=100)
    contact = forms.CharField(max_length=150)
    message = forms.CharField(max_length=4000, required=False, widget=forms.Textarea(attrs={"rows": 4}))
    plan = forms.CharField(required=False, widget=forms.HiddenInput())   # a website plan the message is about
    fax = forms.CharField(required=False)   # the bot check's trap (apps/core/guard.py reads it)

    def __init__(self, *args, t=None, **kwargs):
        super().__init__(*args, **kwargs)
        t = t or {}
        for name, field in self.fields.items():
            field.label = t.get("labels", {}).get(name, field.label)
            field.error_messages["required"] = t.get("required", field.error_messages["required"])
            field.widget.attrs["aria-describedby"] = f"contact-{name}-error" + (" contact-contact-help" if name == "contact" else "")
        self.fields["name"].widget.attrs["autocomplete"] = "name"
        self.fields["contact"].widget.attrs.update({"autocomplete": "off", "autocapitalize": "none", "spellcheck": "false"})
        self.fields["message"].widget.attrs["placeholder"] = t.get("message_ph", "")
        self.fields["fax"].widget.attrs.update({"tabindex": "-1", "autocomplete": "off", "aria-hidden": "true"})

    def clean_plan(self):
        plan = self.cleaned_data.get("plan") or ""
        return plan if plan in KEYS else ""

    def lead_fields(self):
        """The cleaned form as fields of a Lead: the one contact line becomes its email or its phone."""
        data = self.cleaned_data
        contact, email = data["contact"].strip(), ""
        try:
            validate_email(contact)
            email = contact.lower()
        except ValidationError:
            pass
        return {"name": data["name"].strip(), "email": email, "phone": "" if email else contact[:40],
                "message": data["message"].strip(), "plan": data["plan"]}
