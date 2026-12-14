from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User

@admin.register(User)
class CivicUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (("Civic role", {"fields": ("role", "phone", "department")}),)
    list_display = ("username", "role", "department", "is_staff")
