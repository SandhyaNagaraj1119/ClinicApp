from django.urls import path
from .views import (
    UserRegisterView,
    CustomAuthToken,
    UserProfileView,
    DoctorListView,
    AppointmentCreateView,
    AppointmentListView,
)

urlpatterns = [
    # Authentication endpoints
    path('register/', UserRegisterView.as_view(), name='user-register'),
    path('login/', CustomAuthToken.as_view(), name='user-login'),
    
    # User profile endpoint
    path('profile/', UserProfileView.as_view(), name='user-profile'),
    
    # Doctor endpoints
    path('doctors/', DoctorListView.as_view(), name='doctor-list'),  # List all doctors
    path('doctors/<int:pk>/', DoctorListView.as_view(), name='doctor-detail'),  # Get specific doctor
    
    # Appointment endpoints
    path('appointments/', AppointmentListView.as_view(), name='appointment-list'),  # List/create appointments
    path('appointments/book/', AppointmentCreateView.as_view(), name='appointment-create'), 
 ] # Book new appointment











# from django.urls import path
# from .views import (
#     UserRegisterView,
#     CustomAuthToken,
#     UserProfileView,
#     DoctorListView,
#     AppointmentCreateView,
#     AppointmentListView,
# )

# urlpatterns = [
#     path('register/', UserRegisterView.as_view(), name='register'),
#     path('login/', CustomAuthToken.as_view(), name='login'),
#     path('profile/', UserProfileView.as_view(), name='profile'),
#     path('doctors/<int:pk>/', DoctorListView.as_view(), name='doctor-list'),
#     path('book-appointment/', AppointmentCreateView.as_view(), name='appointment-create'),
#     path('appointments/', AppointmentListView.as_view(), name='appointment-list'),
# ]
