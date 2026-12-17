from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from web_experiments.admin import ExperimentInline
from .models import User


class OwnedExperimentInline(ExperimentInline):
    fk_name = "owner"


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    profile = (("Профиль", {"fields": ("display_name",)}),)
    fieldsets = UserAdmin.fieldsets + profile
    add_fieldsets = UserAdmin.add_fieldsets + profile
    list_display = ("username", "display_name", "email", "is_staff")
    inlines = [OwnedExperimentInline]
