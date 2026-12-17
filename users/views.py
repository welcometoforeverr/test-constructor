from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, UpdateView

from .forms import CustomUserCreationForm, ProfileForm


class RegisterView(CreateView):
    form_class = CustomUserCreationForm
    template_name = "registration/account.html"
    extra_context = {"title": "Регистрация", "button": "Создать аккаунт"}
    success_url = reverse_lazy("registered")


class ProfileView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    form_class = ProfileForm
    template_name = "registration/account.html"
    extra_context = {"title": "Мой профиль", "profile": True}
    success_url = reverse_lazy("profile")
    success_message = "Профиль обновлён."

    def get_object(self, queryset=None):
        return self.request.user
