from django.urls import path

from . import views

urlpatterns = [

    path('',views.HomeView.as_view(),name='home'),

    path('userregistration/',views.UserRegistration.as_view(),name='userregistration'),

    path('userlogin/', views.UserLogin.as_view(), name='userlogin'),

    path('logout/', views.UserLogout.as_view(), name='logout'),

    path('add_vehicle/', views.AddVehicleView.as_view(), name='add_vehicle'),

    path('vehicle_list/', views.VehicleListView.as_view(), name='vehicle_list'),

    path('vehicle_update/<int:pk>/', views.VehicleUpdateView.as_view(), name='vehicle_update'),

    path('vehicle_delete/<int:pk>/', views.VehicleDeleteView.as_view(), name='vehicle_delete'),

    path('park_vehicle/<int:vehicle_id>/', views.ParkVehicleView.as_view(), name='park_vehicle'),

    path('exit_parking/<int:pk>/', views.ExitParkingView.as_view(), name='exit_parking'),

    path('parking_bill/<int:parking_id>/', views.ParkingBillView.as_view(), name='parking_bill'),

    path('parking_payment/<int:parking_id>/', views.PaymentView.as_view(), name='parking_payment'),

    path('parking_history/', views.ParkingHistoryView.as_view(), name='parking_history'),

    path('thank_you/<int:parking_id>/', views.ThankYouView.as_view(), name='thank_you'),

    path('receipt_download/<int:parking_id>/', views.ReceiptDownloadView.as_view(), name='receipt_download'),

    path('feedback_parking/<int:parking_id>/', views.FeedbackView.as_view(), name='feedback_parking'),

    path('feedback/', views.FeedbackView.as_view(), name='feedback'),

    path('my_feedback/', views.MyFeedbackView.as_view(), name='my_feedback'),

    path('edit_feedback/<int:feedback_id>/', views.EditFeedbackView.as_view(), name='edit_feedback'),
    
    path('delete_feedback/<int:feedback_id>/', views.DeleteFeedbackView.as_view(), name='delete_feedback'),

    path('all_feedback/', views.AllFeedbackView.as_view(), name='all_feedback'),

    path('profile_view/', views.ProfileView.as_view(), name='profile_view'),

    path('profile_update/', views.ProfileUpdateView.as_view(), name='profile_update'),
    
]
