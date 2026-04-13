from django.contrib import admin

from .models import Booking, Workplace


@admin.register(Workplace)
class WorkplaceAdmin(admin.ModelAdmin):
    list_display = ("zone", "number", "place_type", "status")
    list_filter = ("zone", "place_type", "status")
    search_fields = ("zone", "place_type")


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = (
        "workplace",
        "user",
        "booking_date",
        "booking_time",
        "activity_start",
        "status",
    )
    list_filter = ("status", "booking_date", "workplace__zone", "workplace__place_type")
    search_fields = ("user__username", "workplace__zone", "workplace__place_type")
    list_editable = ("status",)
