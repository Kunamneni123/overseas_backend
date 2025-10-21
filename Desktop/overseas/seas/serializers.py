from rest_framework import serializers
from .models import EmailOTP, User, UserPasswordResetOTP
from django.core.mail import send_mail
import random
from django.contrib.auth.hashers import make_password
from django.utils import timezone
from datetime import timedelta 
from django.contrib.auth import authenticate
from .models import User
from rest_framework.authtoken.models import Token
from rest_framework_simplejwt.tokens import RefreshToken


class RegistrationSendOTPSerializer(serializers.ModelSerializer):
    class Meta:
        model = EmailOTP
        fields = ['temp_id', 'email', 'name', 'nationality', 'password']
        read_only_fields = ['temp_id']

    def create(self, validated_data):
        email = validated_data['email']
        otp = str(random.randint(100000, 999999))
        hashed_password = make_password(validated_data['password'])

        # Send OTP
        send_mail(
            subject='Your OTP Code',
            message=f'Your OTP is {otp}',
            from_email='yourapp@example.com',
            recipient_list=[email],
            fail_silently=False,
        )

        # Save OTP record
        obj, created = EmailOTP.objects.update_or_create(
            email=email,
            defaults={
                'otp': otp,
                'name': validated_data['name'],
                'nationality': validated_data['nationality'],
                'password': hashed_password,
                'expires_at': timezone.now() + timedelta(minutes=5),
            }
        )
        return obj

class VerifyOTPSerializer(serializers.Serializer):
    temp_id = serializers.UUIDField()
    otp = serializers.CharField(max_length=6)

    def validate(self, data):
        temp_id = data.get('temp_id')
        otp = data.get('otp')
        try:
            record = EmailOTP.objects.get(temp_id=temp_id)
        except EmailOTP.DoesNotExist:
            raise serializers.ValidationError("Invalid temp_id or OTP")

        # Check OTP match and expiry
        if record.otp != otp:
            raise serializers.ValidationError("Incorrect OTP")
        if record.expires_at < timezone.now():
            raise serializers.ValidationError("OTP expired")

        # Create User
        user = User.objects.create_user(
            email=record.email,
            name=record.name,
            nationality=record.nationality,
            password=None  # set below
        )
        user.password = record.password  # password already hashed
        user.save()

        # Delete OTP record
        record.delete()

        return {
            "status": "success",
            "user_id": user.id,
            "email": user.email
        }


class UserJWTLoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        email = data.get('email')
        password = data.get('password')

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            raise serializers.ValidationError("Invalid email or password")

        if not user.check_password(password):
            raise serializers.ValidationError("Invalid email or password")

        refresh = RefreshToken.for_user(user)

        return {
            "refresh": str(refresh),
            "access": str(refresh.access_token),
            'status': 'success',
            "user_id": user.id,
            "name": user.name,
            "email": user.email,
            "role": "student"
        }


class UserPasswordResetSendOTPSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def validate_email(self, value):
        try:
            User.objects.get(email=value)
            return value
        except User.DoesNotExist:
            raise serializers.ValidationError("No user account found with this email")

    def create(self, validated_data):
        email = validated_data['email']
        otp = str(random.randint(100000, 999999))

        # Send OTP
        send_mail(
            subject='Password Reset OTP',
            message=f'Your password reset OTP is {otp}',
            from_email='yourapp@example.com',
            recipient_list=[email],
            fail_silently=False,
        )

        # Save OTP record
        obj, created = UserPasswordResetOTP.objects.update_or_create(
            email=email,
            defaults={
                'otp': otp,
                'is_verified': False,
                'expires_at': timezone.now() + timedelta(minutes=5),
            }
        )
        return obj

class UserPasswordResetVerifyOTPSerializer(serializers.Serializer):
    temp_id = serializers.UUIDField()
    otp = serializers.CharField(max_length=6)

    def validate(self, data):
        temp_id = data.get('temp_id')
        otp = data.get('otp')
        try:
            record = UserPasswordResetOTP.objects.get(temp_id=temp_id)
        except UserPasswordResetOTP.DoesNotExist:
            raise serializers.ValidationError("Invalid temp_id")

        if record.otp != otp:
            raise serializers.ValidationError("Incorrect OTP")
        if record.is_expired():
            raise serializers.ValidationError("OTP expired")

        return data

    def create(self, validated_data):
        record = UserPasswordResetOTP.objects.get(temp_id=validated_data['temp_id'])
        record.is_verified = True
        record.save()
        return record

class UserPasswordResetSerializer(serializers.Serializer):
    temp_id = serializers.UUIDField()
    new_password = serializers.CharField(min_length=8, write_only=True)

    def validate(self, data):
        temp_id = data.get('temp_id')
        try:
            record = UserPasswordResetOTP.objects.get(temp_id=temp_id)
            if not record.is_verified:
                raise serializers.ValidationError("OTP not verified yet")
            if record.is_expired():
                raise serializers.ValidationError("OTP session expired")
            return data
        except UserPasswordResetOTP.DoesNotExist:
            raise serializers.ValidationError("Invalid temp_id")

    def create(self, validated_data):
        record = UserPasswordResetOTP.objects.get(temp_id=validated_data['temp_id'])
        user = User.objects.get(email=record.email)
        
        # Update user password
        user.set_password(validated_data['new_password'])
        user.save()

        # Delete OTP record
        record.delete()

        return user


class ResendOTPSerializer(serializers.Serializer):
    temp_id = serializers.UUIDField()

    def validate(self, data):
        temp_id = data.get('temp_id')
        try:
            record = EmailOTP.objects.get(temp_id=temp_id)
            return data
        except EmailOTP.DoesNotExist:
            raise serializers.ValidationError("Invalid registration token")

    def create(self, validated_data):
        temp_id = validated_data.get('temp_id')
        record = EmailOTP.objects.get(temp_id=temp_id)
        
        # Generate new OTP
        otp = str(random.randint(100000, 999999))
        
        # Send new OTP
        send_mail(
            subject='Your OTP Code (Resent)',
            message=f'Your OTP is {otp}',
            from_email='yourapp@example.com',
            recipient_list=[record.email],
            fail_silently=False,
        )
        
        # Update OTP and expiry time
        record.otp = otp
        record.expires_at = timezone.now() + timedelta(minutes=5)
        record.save()
        
        return record

# NEW: User Password Reset Resend OTP Serializer
class UserPasswordResetResendOTPSerializer(serializers.Serializer):
    temp_id = serializers.UUIDField()

    def validate(self, data):
        temp_id = data.get('temp_id')
        try:
            record = UserPasswordResetOTP.objects.get(temp_id=temp_id)
            return data
        except UserPasswordResetOTP.DoesNotExist:
            raise serializers.ValidationError("Invalid password reset token")

    def create(self, validated_data):
        temp_id = validated_data.get('temp_id')
        record = UserPasswordResetOTP.objects.get(temp_id=temp_id)
        
        # Generate new OTP
        otp = str(random.randint(100000, 999999))
        
        # Send new OTP
        send_mail(
            subject='Password Reset OTP Code (Resent)',
            message=f'Your password reset OTP is {otp}',
            from_email='yourapp@example.com',
            recipient_list=[record.email],
            fail_silently=False,
        )
        
        # Update OTP and expiry time
        record.otp = otp
        record.is_verified = False  # Reset verification status
        record.expires_at = timezone.now() + timedelta(minutes=5)
        record.save()
        
        return record