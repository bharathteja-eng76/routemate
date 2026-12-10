from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, PassengerProfile, DriverProfile


@admin.register(User)
class RouteMateUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (("Role", {"fields": ("role",)}),)
    list_display = ("username", "email", "role", "is_active")
    list_filter = ("role",)


admin.site.register(PassengerProfile)
admin.site.register(DriverProfile)
