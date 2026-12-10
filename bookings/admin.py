from django.contrib import admin
from .models import Booking, PassengerDetails, Cancellation

admin.site.register(Booking)
admin.site.register(PassengerDetails)
admin.site.register(Cancellation)
