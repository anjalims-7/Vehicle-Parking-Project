from django.contrib import admin

from .models import UserProfile,Vehicle,ParkingSlot,Parking,Feedback

# Register your models here.

admin.site.register(UserProfile)

admin.site.register(Vehicle)

admin.site.register(ParkingSlot)

admin.site.register(Parking)

admin.site.register(Feedback)
