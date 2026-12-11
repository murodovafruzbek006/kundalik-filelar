from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User


class RegisterForm(UserCreationForm):
    """
    Ro'yxatdan o'tish formasi.
    UserCreationForm parolni avtomatik tekshiradi (AUTH_PASSWORD_VALIDATORS)
    va set_password() orqali Argon2 bilan xeshlaydi.
    """
    email = forms.EmailField(required=True, label="Elektron pochta")

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():  # ORM: parametrlangan so'rov
            raise forms.ValidationError("Bu elektron pochta allaqachon ro'yxatdan o'tgan.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
        return user
