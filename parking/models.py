from django.db import models

from django.contrib.auth.models import User

from django.utils import timezone

# Create your models here.

class UserProfile(models.Model) :

    user = models.OneToOneField(User, on_delete=models.CASCADE)

    phone = models.CharField(max_length=15)

    place = models.CharField(max_length=100)

    def __str__(self):
        
        return self.user.username
    
class Vehicle(models.Model):
    VEHICLE_TYPE = (
        ('2W', 'Two Wheeler'),
        ('4W', 'Four Wheeler'),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    vehicle_number = models.CharField(max_length=20)
    vehicle_type = models.CharField(max_length=2, choices=VEHICLE_TYPE)
    model = models.CharField(max_length=50)
    color = models.CharField(max_length=20)

    def __str__(self):
        return f"{self.vehicle_number}-{self.user.username}"
    
class ParkingSlot(models.Model):
    slot_number = models.CharField(max_length=10, unique=True)
    is_occupied = models.BooleanField(default=False)

    def __str__(self):
        return self.slot_number
    
class Parking(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE)
    parking_slot = models.ForeignKey(ParkingSlot, on_delete=models.CASCADE)

    entry_time = models.DateTimeField(auto_now_add=True)
    exit_time = models.DateTimeField(null=True, blank=True)

    is_active = models.BooleanField(default=True)

    # 🔽 ADD THESE
    amount = models.DecimalField(max_digits=8, decimal_places=2, default=0.00)
    payment_status = models.BooleanField(default=False)
    payment_time = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.vehicle} in {self.parking_slot} ({'Active' if self.is_active else 'Exited'})"
    
class Feedback(models.Model):
    parking = models.ForeignKey('Parking', on_delete=models.CASCADE, null=True, blank=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    rating = models.PositiveIntegerField(default=5)  # 1–5 stars
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        if self.parking:
            return f"Feedback by {self.user.username} for Parking {self.parking.id}"
        return f"Feedback by {self.user.username} (General)"
