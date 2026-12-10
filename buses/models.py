from django.db import models


class Bus(models.Model):
    class BusType(models.TextChoices):
        AC_SLEEPER = "ac_sleeper", "AC Sleeper"
        AC_SEATER = "ac_seater", "AC Seater"
        NON_AC_SEATER = "non_ac_seater", "Non-AC Seater"
        VOLVO = "volvo", "Volvo Multi-Axle"

    name = models.CharField(max_length=100)
    registration_number = models.CharField(max_length=20, unique=True)
    bus_type = models.CharField(max_length=15, choices=BusType.choices)
    total_seats = models.PositiveSmallIntegerField()
    amenities = models.CharField(max_length=200, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name_plural = "buses"

    def __str__(self):
        return f"{self.name} ({self.registration_number})"


class Seat(models.Model):
    """Physical seat layout of a bus. Per-trip availability is derived from bookings."""
    bus = models.ForeignKey(Bus, on_delete=models.CASCADE, related_name="seats")
    number = models.CharField(max_length=5)
    row = models.PositiveSmallIntegerField()
    column = models.PositiveSmallIntegerField()
    is_window = models.BooleanField(default=False)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["bus", "number"], name="unique_seat_per_bus")]
        ordering = ["row", "column"]

    def __str__(self):
        return f"{self.bus.registration_number} - {self.number}"
