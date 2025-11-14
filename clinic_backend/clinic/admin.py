from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Doctor, Department, Appointment

admin.site.register(User, UserAdmin)
admin.site.register(Department)
admin.site.register(Doctor)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('patient_name', 'doctor', 'appointment_date', 'status')
    list_filter = ('appointment_date', 'doctor')
    search_fields = ('patient_name', 'doctor__user__first_name')