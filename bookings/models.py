import uuid
from django.conf import settings
from django.db import models
from django.db.models import Q


def new_booking_id():
    return "RM" + uuid.uuid4().hex[:8].upper()


class Booking(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        CONFIRMED = "confirmed", "Confirmed"
        CANCEL_REQUESTED = "cancel_requested", "Cancellation Requested"
        CANCELLED = "cancelled", "Cancelled"

    booking_id = models.CharField(max_length=12, unique=True, default=new_booking_id, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="bookings")
    trip = models.ForeignKey("routes.Trip", on_delete=models.PROTECT, related_name="bookings")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.booking_id


class PassengerDetails(models.Model):
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name="passengers")
    trip = models.ForeignKey("routes.Trip", on_delete=models.PROTECT, related_name="passengers")
    seat = models.ForeignKey("buses.Seat", on_delete=models.PROTECT)
    name = models.CharField(max_length=100)
    age = models.PositiveSmallIntegerField()
    gender = models.CharField(max_length=1, choices=[("M", "Male"), ("F", "Female"), ("O", "Other")])
    is_active = models.BooleanField(default=True)

    class Meta:
        constraints = [
            # Database-level guarantee: one active passenger per seat per trip.
            models.UniqueConstraint(fields=["trip", "seat"], condition=Q(is_active=True), name="unique_active_seat_per_trip"),
            models.CheckConstraint(condition=Q(age__gte=1, age__lte=120), name="valid_age"),
        ]

    def __str__(self):
        return f"{self.name} - {self.seat.number}"


class Cancellation(models.Model):
    class Status(models.TextChoices):
        REQUESTED = "requested", "Requested"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"

    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name="cancellation")
    reason = models.CharField(max_length=250, blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.REQUESTED)
    refund_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    requested_at = models.DateTimeField(auto_now_add=True)
    decided_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Cancellation of {self.booking.booking_id}"
