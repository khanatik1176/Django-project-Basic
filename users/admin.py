from django.contrib import admin
from .models import User


@admin.register(User)
class AdminUserAdmin(admin.ModelAdmin):
    list_display = ("id", "username", "email", "role", "is_banned", "is_staff", "is_active")
    ordering = ("id",)
    search_fields = ("username", "email", "role__name")
