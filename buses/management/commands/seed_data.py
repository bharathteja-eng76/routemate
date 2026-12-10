from datetime import timedelta
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.utils import timezone

from accounts.models import User, DriverProfile, PassengerProfile
from buses.models import Bus, Seat
from routes.models import Route, Trip

ROUTES = [("Chennai", "Bengaluru", 350, 6.5), ("Hyderabad", "Chennai", 630, 8.25),
          ("Bengaluru", "Hyderabad", 570, 7.75), ("Madurai", "Chennai", 460, 4.83)]


class Command(BaseCommand):
    help = "Load demo data: users for each role, buses, routes and trips."

    def handle(self, *args, **opts):
        mgr, _ = User.objects.get_or_create(username="manager", defaults={
            "email": "manager@routemate.test", "role": "manager", "is_staff": True, "first_name": "Maya"})
        mgr.set_password("Manager@123"); mgr.save()
        drivers = []
        for i, name in enumerate(["Ravi", "Karthik"], start=1):
            u, _ = User.objects.get_or_create(username=f"driver{i}", defaults={
                "email": f"driver{i}@routemate.test", "role": "driver", "first_name": name})
            u.set_password("Driver@123"); u.save()
            p, _ = DriverProfile.objects.get_or_create(user=u, defaults={
                "phone": f"98400000{i:02d}", "license_number": f"TN0120230{i}001", "experience_years": 5 + i})
            drivers.append(p)
        u, _ = User.objects.get_or_create(username="passenger", defaults={
            "email": "passenger@routemate.test", "role": "passenger", "first_name": "Anitha"})
        u.set_password("Passenger@123"); u.save()
        PassengerProfile.objects.get_or_create(user=u, defaults={"phone": "9876543210"})

        specs = [("RouteMate Express", "TN01RM1001", "ac_sleeper"), ("Sunrise Volvo", "TN01RM1002", "volvo"),
                 ("City Rider", "TN01RM1003", "ac_seater"), ("Temple Link", "TN01RM1004", "non_ac_seater")]
        buses = []
        for n, reg, t in specs:
            b, created = Bus.objects.get_or_create(registration_number=reg, defaults={
                "name": n, "bus_type": t, "total_seats": 40, "amenities": "WiFi, Charging, Water"})
            if created:  # 10 rows x 4 columns (2+2 layout), labelled 1A..10D
                for r in range(1, 11):
                    for c, letter in enumerate("ABCD", start=1):
                        Seat.objects.create(bus=b, number=f"{r}{letter}", row=r, column=c, is_window=letter in "AD")
            buses.append(b)

        now = timezone.now().replace(hour=6, minute=0, second=0, microsecond=0)
        for idx, (o, d, km, hrs) in enumerate(ROUTES):
            route, _ = Route.objects.get_or_create(origin=o, destination=d, defaults={"distance_km": km})
            Route.objects.get_or_create(origin=d, destination=o, defaults={"distance_km": km})
            for day in range(1, 8):
                dep = now + timedelta(days=day, hours=idx * 2)
                Trip.objects.get_or_create(bus=buses[idx], departure_time=dep, defaults={
                    "route": route, "arrival_time": dep + timedelta(hours=hrs), "driver": drivers[idx % 2],
                    "price": Decimal(500 + idx * 150)})
        self.stdout.write(self.style.SUCCESS(
            "Seeded. Logins: manager/Manager@123, driver1/Driver@123, passenger/Passenger@123"))
