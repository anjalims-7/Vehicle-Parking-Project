from django.shortcuts import render,redirect,get_object_or_404

from django.utils import timezone

from django.views import View

from django.contrib.auth.models import User

from django.contrib import messages

from .models import UserProfile,Vehicle,ParkingSlot,Parking,Feedback

from .forms import VehicleForm,FeedbackForm

from django.contrib.auth import authenticate, login, logout

from django.contrib.auth.mixins import LoginRequiredMixin

import math

from django.http import HttpResponse

from django.template.loader import get_template

from xhtml2pdf import pisa

# Create your views here.

class HomeView(View) :

    template = 'parking/home.html'

    def get(self,request,*args,**kwargs) :

        return render(request,self.template)
    
class UserRegistration(View):
    template = 'parking/userregistration.html'

    def get(self, request, *args, **kwargs):
        return render(request, self.template)

    def post(self, request, *args, **kwargs):
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        phone = request.POST.get('phone')
        place = request.POST.get('place')

        # Ensure all fields are provided
        if not all([username, email, password, phone, place]):
            return render(request, self.template)

        # Check if username already exists
        if User.objects.filter(username=username).exists():
            return render(request, self.template)

        # Check if email already exists
        if User.objects.filter(email=email).exists():
            return render(request, self.template)

        # Create the user
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        # Create user profile
        UserProfile.objects.create(
            user=user,
            phone=phone,
            place=place
        )

        # Redirect to home after successful registration
        return redirect('home')
    
class UserLogin(View):
    template = 'parking/userlogin.html'

    def get(self, request):
        return render(request, self.template)

    def post(self, request):
        email = request.POST.get('email')
        password = request.POST.get('password')

        # Check if both fields are provided
        if not email or not password:
            return render(request, self.template)

        try:
            user_obj = User.objects.get(email=email)
            user = authenticate(
                request,
                username=user_obj.username,
                password=password
            )
        except User.DoesNotExist:
            user = None

        if user is not None:
            login(request, user)
            return redirect('home')   
        else:
            return render(request, self.template)
        
class UserLogout(View):
    def get(self, request):
        logout(request)
        return redirect('home')
    
class AddVehicleView(LoginRequiredMixin, View):
    template = 'parking/add_vehicle.html'  

    def get(self, request, *args, **kwargs):
        form = VehicleForm()
        return render(request, self.template, {'form': form})

    def post(self, request, *args, **kwargs):
        form = VehicleForm(request.POST)
        if form.is_valid():
            vehicle = form.save(commit=False)
            vehicle.user = request.user
            vehicle.save()
            return redirect('home')
        return render(request, self.template, {'form': form})

class VehicleListView(LoginRequiredMixin, View):
    template = 'parking/vehicle_list.html'

    def get(self, request, *args, **kwargs):
        vehicles = Vehicle.objects.filter(user=request.user)

        active_parkings = Parking.objects.filter(
            user=request.user,
            is_active=True
        )

        # vehicle_id -> parking object
        parking_map = {p.vehicle_id: p for p in active_parkings}

        # attach parking info to vehicle object
        for v in vehicles:
            v.active_parking = parking_map.get(v.id)

        return render(request, self.template, {
            'vehicles': vehicles
        })

class VehicleUpdateView(LoginRequiredMixin, View):
    template = 'parking/update_vehicle.html'

    def get(self, request, pk):
        vehicle = get_object_or_404(Vehicle, pk=pk, user=request.user)
        form = VehicleForm(instance=vehicle)
        return render(request, self.template, {'form': form})

    def post(self, request, pk):
        vehicle = get_object_or_404(Vehicle, pk=pk, user=request.user)
        form = VehicleForm(request.POST, instance=vehicle)
        if form.is_valid():
            form.save()
            return redirect('vehicle_list')
        return render(request, self.template, {'form': form})
    
class VehicleDeleteView(LoginRequiredMixin, View):
    def get(self, request, pk):
        vehicle = get_object_or_404(Vehicle, pk=pk, user=request.user)
        vehicle.delete()
        return redirect('vehicle_list')

class ProfileView(LoginRequiredMixin, View):
    template = 'parking/profile.html'

    def get(self, request, *args, **kwargs):
        user_profile = request.user.userprofile
        context = {
            'user': request.user,
            'profile': user_profile
        }
        return render(request, self.template, context)

class ProfileUpdateView(LoginRequiredMixin, View):
    template = 'parking/profile_update.html'

    def get(self, request, *args, **kwargs):
        user_profile = request.user.userprofile
        context = {
            'profile': user_profile
        }
        return render(request, self.template, context)

    def post(self, request, *args, **kwargs):
        user = request.user
        profile = user.userprofile

        # get form values
        username = request.POST.get('username')
        phone = request.POST.get('phone')
        place = request.POST.get('place')

        # update User model (name)
        user.username = username
        user.save()

        # update profile model
        profile.phone = phone
        profile.place = place
        profile.save()

        return redirect('profile_view')  # change to your profile page url name

    
class ParkVehicleView(LoginRequiredMixin, View):
    template = 'parking/park_vehicle.html'

    def get(self, request, vehicle_id=None):
        vehicles = Vehicle.objects.filter(user=request.user)
        selected_vehicle = None

        if vehicle_id:
            selected_vehicle = get_object_or_404(
                Vehicle,
                id=vehicle_id,
                user=request.user
            )

        available_slots = ParkingSlot.objects.filter(is_occupied=False)

        return render(request, self.template, {
            'vehicles': vehicles,
            'selected_vehicle': selected_vehicle,
            'available_slots': available_slots
        })

    def post(self, request, vehicle_id=None):
        vehicle_id = request.POST.get('vehicle')
        slot_id = request.POST.get('slot')

        vehicle = get_object_or_404(
            Vehicle,
            id=vehicle_id,
            user=request.user
        )
        slot = get_object_or_404(ParkingSlot, id=slot_id)

        # ❗ PREVENT DOUBLE PARKING
        if Parking.objects.filter(vehicle=vehicle, is_active=True).exists():
            messages.error(request, "This vehicle is already parked.")
            return redirect('vehicle_list')

        # ✅ CREATE PARKING ENTRY
        Parking.objects.create(
            user=request.user,
            vehicle=vehicle,
            parking_slot=slot,
            is_active=True   # 🔥 THIS WAS MISSING
        )

        # ✅ MARK SLOT AS OCCUPIED
        slot.is_occupied = True
        slot.save()

        messages.success(request, "Vehicle parked successfully.")
        return redirect('vehicle_list')
    
class ExitParkingView(LoginRequiredMixin, View):

    def get(self, request, pk):
        parking = get_object_or_404(
            Parking,
            pk=pk,
            user=request.user,
            is_active=True
        )

        # set exit details
        parking.exit_time = timezone.now()
        parking.is_active = False

        # calculate duration
        duration = parking.exit_time - parking.entry_time
        total_minutes = duration.total_seconds() / 60

        # billing logic
        rate_per_hour = 20  # ₹20 per hour
        hours = math.ceil(total_minutes / 60)  # charge partial hour
        parking.amount = hours * rate_per_hour

        parking.save()

        # free the parking slot
        slot = parking.parking_slot
        slot.is_occupied = False
        slot.save()

        messages.success(request, "Vehicle exited successfully")

        # go to bill page
        return redirect('parking_bill', parking.id)

class ParkingBillView(LoginRequiredMixin, View):

    def get(self, request, parking_id):
        parking = get_object_or_404(
            Parking,
            id=parking_id,
            user=request.user,
            is_active=False
        )

        # duration for display
        duration = parking.exit_time - parking.entry_time
        total_minutes = int(duration.total_seconds() / 60)
        hours = total_minutes // 60
        minutes = total_minutes % 60

        context = {
            'parking': parking,
            'hours': hours,
            'minutes': minutes,
            'amount': parking.amount
        }

        return render(request, 'parking/parking_bill.html', context)
    
class PaymentView(LoginRequiredMixin, View):

    def get(self, request, parking_id):
        parking = get_object_or_404(Parking, id=parking_id, user=request.user)

        return render(request, 'parking/payment.html', {
            'parking': parking
        })

    def post(self, request, parking_id):
        parking = get_object_or_404(Parking, id=parking_id, user=request.user)

        # mark payment done (logical only)
        parking.payment_status = True
        parking.payment_time = timezone.now()
        parking.save()
        return redirect('thank_you', parking.id)
    
class ThankYouView(View):
    def get(self, request, parking_id):
        parking = get_object_or_404(Parking, id=parking_id, user=request.user)
        return render(request, 'parking/thank_you.html', {
            'parking': parking
        })
    
class ParkingHistoryView(LoginRequiredMixin, View):
    template = 'parking/parking_history.html'

    def get(self, request):
        parkings = Parking.objects.filter(
            user=request.user
        ).order_by('-entry_time')

        return render(request, self.template, {
            'parkings': parkings
        })
    
class ReceiptDownloadView(LoginRequiredMixin, View):
    def get(self, request, parking_id):
        parking = get_object_or_404(Parking, id=parking_id, user=request.user)

        template_path = 'parking/receipt.html'
        context = {'parking': parking}

        # Create a Django response object, and specify content_type as pdf
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="receipt_{parking.id}.pdf"'

        # Find the template and render it.
        template = get_template(template_path)
        html = template.render(context)

        # Create PDF
        pisa_status = pisa.CreatePDF(html, dest=response)

        # if error then show some message
        if pisa_status.err:
            return HttpResponse('We had some errors while generating the PDF.')

        return response
    
class FeedbackView(LoginRequiredMixin, View):
    """
    Handles both:
    1. Feedback from Thank You page (linked to parking)
    2. Feedback from Navbar (general)
    """
    def get(self, request, parking_id=None):
        form = FeedbackForm()
        context = {'form': form, 'parking_id': parking_id}
        return render(request, 'parking/feedback.html', context)

    def post(self, request, parking_id=None):
        form = FeedbackForm(request.POST)
        if form.is_valid():
            feedback = form.save(commit=False)
            feedback.user = request.user
            if parking_id:
                feedback.parking_id = parking_id
            feedback.save()

            # Redirect logic
            if parking_id:
                # Came from Thank You page
                return redirect('thank_you', parking_id=parking_id)
            else:
                # Came from navbar
                return redirect('home')

        return render(request, 'parking/feedback.html', {'form': form, 'parking_id': parking_id})
    
class MyFeedbackView(LoginRequiredMixin, View):
    def get(self, request):
        # Get all feedbacks submitted by this user
        feedbacks = Feedback.objects.filter(user=request.user).order_by('-created_at')
        return render(request, 'parking/my_feedback.html', {'feedbacks': feedbacks})
    
class EditFeedbackView(LoginRequiredMixin, View):
    def get(self, request, feedback_id):
        feedback = get_object_or_404(Feedback, id=feedback_id, user=request.user)
        form = FeedbackForm(instance=feedback)
        return render(request, 'parking/edit_feedback.html', {'form': form})

    def post(self, request, feedback_id):
        feedback = get_object_or_404(Feedback, id=feedback_id, user=request.user)
        form = FeedbackForm(request.POST, instance=feedback)
        if form.is_valid():
            form.save()
            return redirect('my_feedback')
        return render(request, 'parking/edit_feedback.html', {'form': form})
    
class DeleteFeedbackView(LoginRequiredMixin, View):
    def get(self, request, feedback_id):
        feedback = get_object_or_404(Feedback, id=feedback_id, user=request.user)
        feedback.delete()
        return redirect('my_feedback')

class AllFeedbackView(LoginRequiredMixin, View):
    def get(self, request):
        feedbacks = Feedback.objects.all().order_by('-created_at')
        return render(request, 'parking/all_feedback.html', {'feedbacks': feedbacks})
    