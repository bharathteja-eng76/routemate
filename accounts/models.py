from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator
from django.db import models

phone_validator = RegexValidator(r"^\+?\d{10,13}$", "Enter a valid phone number.")


class User(AbstractUser):
    class Role(models.TextChoices):
        MANAGER = "manager", "Manager"
        DRIVER = "driver", "Driver"
        PASSENGER = "passenger", "Passenger"

    email = models.EmailField(unique=True)
    role = models.CharField(max_length=10, choices=Role.choices, default=Role.PASSENGER)

    @property
    def is_manager(self):
        return self.role == self.Role.MANAGER

    @property
    def is_driver(self):
        return self.role == self.Role.DRIVER

    @property
    def is_passenger(self):
        return self.role == self.Role.PASSENGER


class PassengerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="passenger_profile")
    phone = models.CharField(max_length=14, validators=[phone_validator], blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=1, choices=[("M", "Male"), ("F", "Female"), ("O", "Other")], blank=True)

    def __str__(self):
        return f"Passenger: {self.user.get_full_name() or self.user.username}"


class DriverProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="driver_profile")
    phone = models.CharField(max_length=14, validators=[phone_validator])
    license_number = models.CharField(max_length=30, unique=True)
    experience_years = models.PositiveSmallIntegerField(default=0)

    def __str__(self):
        return f"Driver: {self.user.get_full_name() or self.user.username}"
