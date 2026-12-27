import re

from django import forms

HANDLE_RE = re.compile(r"^[A-Za-z0-9._]{1,30}$")
PASSWORD_MIN = 8
ANYWHERE = "Worldwide"   # the audience of every package: nobody picks a country


def clean_handle(value):
    """'@brand', 'instagram.com/brand/', 'https://www.instagram.com/brand?igsh=..', 'tiktok.com/@brand/video/1'
    -> 'brand'. A TikTok short link (vm.tiktok.com/...) names no account and stays unreadable."""
    value = (value or "").strip()
    m = re.search(r"instagram\.com/([^/?#\s]+)", value, re.I) or re.search(r"tiktok\.com/@([^/?#\s]+)", value, re.I)
    if m:
        value = m.group(1)
    return value.lstrip("@").strip().strip("/")


class _UIForm(forms.Form):
    """Labels, placeholders and errors come from the page language's UI strings."""

    labels = {}
    placeholders = {}

    def __init__(self, *args, ui=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.ui = ui or {}
        for name, key in self.labels.items():
            if name in self.fields:
                self.fields[name].label = self.ui.get(key)
        for name, key in self.placeholders.items():
            if name in self.fields:
                self.fields[name].widget.attrs["placeholder"] = self.ui.get(key, "")
        for name, field in self.fields.items():
            field.error_messages["required"] = self.ui.get("err_required", field.error_messages["required"])
            # Screen readers hear the error and the help text with the field.
            field.widget.attrs["aria-describedby"] = f"{name}-help {name}-error"
        if "email" in self.fields:
            self.fields["email"].widget.attrs.update({"autocomplete": "email", "inputmode": "email", "spellcheck": "false",
                                                      "autocapitalize": "none"})
            self.fields["email"].error_messages["invalid"] = self.ui.get("err_email", "Enter a valid email.")

    def clean_email(self):
        return (self.cleaned_data["email"] or "").strip().lower()

    def _password(self):
        password = self.cleaned_data["password"]
        if len(password) < PASSWORD_MIN:
            raise forms.ValidationError(self.ui.get("err_password", "Use at least 8 characters."))
        return password


def usable_handle(value):
    """What somebody typed as an Instagram or TikTok username (at Stripe, or in the dashboard) as the username itself,
    lower case, or "" when it cannot be one. '@Your.Brand ' and a pasted profile link both work. A space inside
    is never mended: usernames have none, so 'my brand page' is a sentence, not an account to promote."""
    handle = clean_handle(value)
    return handle.lower() if HANDLE_RE.match(handle) else ""


class HandleForm(_UIForm):
    """The Instagram or TikTok username, asked in the dashboard only when what was typed on Stripe's payment page could
    not be read. `ui`: the package's platform words."""

    handle = forms.CharField(max_length=120)
    labels = {"handle": "f_handle"}
    placeholders = {"handle": "f_handle_ph"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["handle"].widget.attrs.update({"autocomplete": "off", "autocapitalize": "none", "autocorrect": "off",
                                                   "spellcheck": "false", "inputmode": "text", "enterkeyhint": "go"})

    def clean_handle(self):
        handle = usable_handle(self.cleaned_data["handle"])
        if not handle:
            raise forms.ValidationError(self.ui.get("err_handle", "Enter a valid username."))
        return handle


class LoginForm(_UIForm):
    email = forms.EmailField(max_length=150)
    password = forms.CharField(widget=forms.PasswordInput(attrs={"autocomplete": "current-password"}), strip=False)
    labels = {"email": "f_email", "password": "f_password"}
    placeholders = {"email": "f_email_ph"}


class SignupForm(_UIForm):
    """An address and one password. A longer form would lose the buyer; everything else is asked once, at Stripe."""

    email = forms.EmailField(max_length=150)
    password = forms.CharField(widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}), strip=False)
    labels = {"email": "f_email", "password": "f_password"}
    placeholders = {"email": "f_email_ph"}

    def clean_password(self):
        return self._password()


class CodeForm(_UIForm):
    """The six digits from the email. '123 456' and '123-456' are read as well."""

    code = forms.CharField(max_length=20, widget=forms.TextInput(attrs={
        "autocomplete": "one-time-code", "inputmode": "numeric", "enterkeyhint": "go", "autocapitalize": "none", "spellcheck": "false"}))
    labels = {"code": "f_code"}

    def clean_code(self):
        digits = re.sub(r"[^0-9]", "", self.cleaned_data["code"])
        if len(digits) != 6:
            raise forms.ValidationError(self.ui.get("err_code_digits", "The code has six digits."))
        return digits


class ResetRequestForm(_UIForm):
    email = forms.EmailField(max_length=150)
    labels = {"email": "f_email"}
    placeholders = {"email": "f_email_ph"}


class NewPasswordForm(_UIForm):
    password = forms.CharField(widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}), strip=False)
    labels = {"password": "new_password"}

    def clean_password(self):
        return self._password()
