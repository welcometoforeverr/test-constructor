from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import User


class AccountFields(forms.ModelForm):
    email = forms.EmailField(label="Электронная почта")
    display_name = forms.CharField(label="Имя для отображения", max_length=80)

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        others = User.objects.exclude(pk=self.instance.pk)
        if others.filter(email__iexact=email).exists():
            raise forms.ValidationError("Этот адрес уже используется.")
        return email


class CustomUserCreationForm(AccountFields, UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "display_name", "email")


class ProfileForm(AccountFields):
    class Meta:
        model = User
        fields = ("display_name", "email")
