from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class Route(models.Model):
    origin = models.CharField(max_length=60)
    destination = models.CharField(max_length=60)
    distance_km = models.PositiveIntegerField()
    is_active = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["origin", "destination"], name="unique_route"),
            models.CheckConstraint(condition=~models.Q(origin=models.F("destination")), name="origin_ne_destination"),
        ]

    def __str__(self):
        return f"{self.origin} → {self.destination}"


class Trip(models.Model):
    class Status(models.TextChoices):
        SCHEDULED = "scheduled", "Scheduled"
        STARTED = "started", "Started"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"

    route = models.ForeignKey(Route, on_delete=models.PROTECT, related_name="trips")
    bus = models.ForeignKey("buses.Bus", on_delete=models.PROTECT, related_name="trips")
    driver = models.ForeignKey("accounts.DriverProfile", on_delete=models.SET_NULL, null=True, blank=True, related_name="trips")
    departure_time = models.DateTimeField()
    arrival_time = models.DateTimeField()
    price = models.DecimalField(max_digits=8, decimal_places=2)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.SCHEDULED)
    progress_note = models.CharField(max_length=200, blank=True)

    class Meta:
        constraints = [
            models.CheckConstraint(condition=models.Q(arrival_time__gt=models.F("departure_time")), name="arrival_after_departure"),
            models.CheckConstraint(condition=models.Q(price__gt=0), name="positive_price"),
            models.UniqueConstraint(fields=["bus", "departure_time"], name="unique_bus_departure"),
        ]
        ordering = ["departure_time"]

    def clean(self):
        if self.arrival_time and self.departure_time and self.arrival_time <= self.departure_time:
            raise ValidationError("Arrival must be after departure.")

    @property
    def duration(self):
        return self.arrival_time - self.departure_time

    def booked_seat_ids(self):
        return set(self.passengers.filter(is_active=True).values_list("seat_id", flat=True))

    def available_seats(self):
        return self.bus.total_seats - len(self.booked_seat_ids())

    def __str__(self):
        return f"{self.route} on {self.departure_time:%d %b %Y %H:%M}"
