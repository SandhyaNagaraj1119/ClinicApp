from rest_framework import serializers
from django.contrib.auth import get_user_model
from rest_framework.authtoken.models import Token
from .models import Department, Doctor, Appointment
from django.db import IntegrityError
from django.utils import timezone
from django.core.validators import validate_email
from django.core.exceptions import ValidationError as DjangoValidationError
import time

User = get_user_model()

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'first_name', 'last_name', 'email')
        read_only_fields = ('id', 'username')  



class UserRegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    token = serializers.SerializerMethodField(read_only=True)
    
    class Meta:
        model = User
        fields = ('id', 'username', 'password', 'first_name', 'last_name', 'email', 'token')
        extra_kwargs = {
            'password': {'write_only': True},
            'username': {'required': True},
            'email': {'required': False},
        }
    
    def get_token(self, obj):
        token, created = Token.objects.get_or_create(user=obj)
        return token.key
    
    def validate(self, data):
        if User.objects.filter(username=data['username']).exists():
            raise serializers.ValidationError({'username': 'This username is already taken.'})
        return data
    
    def create(self, validated_data):
        try:
            user = User.objects.create_user(
                username=validated_data['username'],
                password=validated_data['password'],
                first_name=validated_data.get('first_name', ''),
                last_name=validated_data.get('last_name', ''),
                email=validated_data.get('email', ''),
                is_patient=True
            )
            return user
        except Exception as e:
            raise serializers.ValidationError({'error': str(e)})

class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at')

class DoctorSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    department = DepartmentSerializer(read_only=True)
    department_id = serializers.PrimaryKeyRelatedField(
        queryset=Department.objects.all(),
        source='department',
        write_only=True,
        required=True
    )
    
    class Meta:
        model = Doctor
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at', 'user')
        depth = 1
    
    def validate_specialization(self, value):
        if len(value) < 3:
            raise serializers.ValidationError("Specialization must be at least 3 characters long.")
        return value
    
class AppointmentSerializer(serializers.ModelSerializer):
    doctor = DoctorSerializer(read_only=True)
    doctor_id = serializers.PrimaryKeyRelatedField(
        queryset=Doctor.objects.all(), 
        source='doctor', 
        write_only=True,
        required=True
    )
    patient_name = serializers.CharField(
        required=True,
        max_length=100,
        error_messages={
            'required': 'Patient name is required',
            'blank': 'Patient name cannot be blank'
        }
    )
    age = serializers.IntegerField(
        required=True,
        min_value=0,
        max_value=120,
        error_messages={
            'required': 'Age is required',
            'min_value': 'Age must be at least 0',
            'max_value': 'Age cannot exceed 120'
        }
    )

    class Meta:
        model = Appointment
        fields = [
            'id',
            'doctor',
            'doctor_id',
            'patient',
            'patient_name',
            'age',
            'appointment_date',
            'appointment_time',
            'reason',
            'status',
            'created_at',
            
        ]
        read_only_fields = ('patient', 'status', 'created_at')
        extra_kwargs = {
            'appointment_date': {'required': True},
            'appointment_time': {'required': True},
            'reason': {'required': False, 'allow_blank': True}
        }

    def validate_appointment_date(self, value):
        """Validate appointment date is in future and not on weekend"""
        if value < timezone.now().date():
            raise serializers.ValidationError("Appointment date cannot be in the past.")
        if value.weekday() >= 5:  # Saturday=5, Sunday=6
            raise serializers.ValidationError("Appointments are not available on weekends.")
        return value

    def validate_appointment_time(self, value):
        """Validate appointment time is during working hours"""
        if not (time(9, 0) <= value <= time(17, 0)):
            raise serializers.ValidationError("Appointments must be between 9:00 AM and 5:00 PM")
        return value

    def validate(self, data):
        """Additional validation that requires multiple fields"""
        # Ensure patient_name is not just whitespace
        if 'patient_name' in data and not data['patient_name'].strip():
            raise serializers.ValidationError({
                'patient_name': 'Please provide a valid name'
            })
        
        return data

    def create(self, validated_data):
        """Handle appointment creation with automatic patient assignment"""
        try:
            # Automatically set the patient to current user
            validated_data['patient'] = self.context['request'].user
            
            # Create the appointment
            appointment = Appointment.objects.create(**validated_data)
            return appointment
            
        except IntegrityError as e:
            raise serializers.ValidationError({
                'database_error': str(e)
            })
        except Exception as e:
            raise serializers.ValidationError({
                'creation_error': str(e)
            })