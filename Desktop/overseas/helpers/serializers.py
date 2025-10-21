from rest_framework import serializers
from .models import HelperOTP, Helper, HelperPasswordResetOTP
from django.core.mail import send_mail
import random
from django.contrib.auth.hashers import make_password
from django.utils import timezone
from datetime import timedelta
from rest_framework_simplejwt.tokens import RefreshToken

class HelperSendOTPSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = HelperOTP
        fields = ['temp_id', 'name', 'email', 'password', 'university', 'state', 'pincode']
        read_only_fields = ['temp_id']

    def create(self, validated_data):
        email = validated_data['email']
        otp = str(random.randint(100000, 999999))
        hashed_password = make_password(validated_data['password'])

        # Send OTP to email
        send_mail(
            subject='Your OTP Code for Helper Registration',
            message=f'Your OTP is {otp}',
            from_email='yourapp@example.com',
            recipient_list=[email],
            fail_silently=False,
        )

        # Save OTP record (update if exists)
        obj, created = HelperOTP.objects.update_or_create(
            email=email,
            defaults={
                'otp': otp,
                'name': validated_data['name'],
                'password': hashed_password,
                'university': validated_data['university'],
                'state': validated_data['state'],
                'pincode': validated_data['pincode'],
                'expires_at': timezone.now() + timedelta(minutes=5),
            }
        )
        return obj

class HelperVerifyOTPSerializer(serializers.Serializer):
    temp_id = serializers.UUIDField()
    otp = serializers.CharField(max_length=6)

    def validate(self, data):
        temp_id = data.get('temp_id')
        otp = data.get('otp')
        try:
            record = HelperOTP.objects.get(temp_id=temp_id)
        except HelperOTP.DoesNotExist:
            raise serializers.ValidationError("Invalid temp_id or OTP")

        if record.otp != otp:
            raise serializers.ValidationError("Incorrect OTP")

        if record.expires_at < timezone.now():
            raise serializers.ValidationError("OTP expired")

        # Create Helper
        helper = Helper.objects.create(
            name=record.name,
            email=record.email,
            password=record.password,
            university=record.university,
            state=record.state,
            pincode=record.pincode,
        )

        record.delete()

        return {
            "status": "success",
            "message": "Helper created successfully",
            "helper_id": helper.id,
            "email": helper.email
        }

class HelperJWTLoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        email = data.get('email')
        password = data.get('password')

        try:
            helper = Helper.objects.get(email=email)
        except Helper.DoesNotExist:
            raise serializers.ValidationError("Invalid email or password")

        if not helper.check_password(password):
            raise serializers.ValidationError("Invalid email or password")

        # Generate custom JWT manually
        refresh = RefreshToken()
        refresh['helper_id'] = helper.id
        refresh['email'] = helper.email
        refresh['role'] = 'helper'

        return {
            "refresh": str(refresh),
            "access": str(refresh.access_token),
            'status': 'success',
            "helper_id": helper.id,
            "university": helper.university,
            "state": helper.state,
            "pincode": helper.pincode,
            "name": helper.name,
            "email": helper.email,
            "role": "helper"
        }

class HelperSerializer(serializers.ModelSerializer):
    class Meta:
        model = Helper
        fields = ['id', 'email', 'name', 'university', 'state', 'pincode', 'created_at', 'updated_at']

class HelperPasswordResetSendOTPSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def validate_email(self, value):
        try:
            Helper.objects.get(email=value)
            return value
        except Helper.DoesNotExist:
            raise serializers.ValidationError("No helper account found with this email")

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
        obj, created = HelperPasswordResetOTP.objects.update_or_create(
            email=email,
            defaults={
                'otp': otp,
                'is_verified': False,
                'expires_at': timezone.now() + timedelta(minutes=5),
            }
        )
        return obj

class HelperPasswordResetVerifyOTPSerializer(serializers.Serializer):
    temp_id = serializers.UUIDField()
    otp = serializers.CharField(max_length=6)

    def validate(self, data):
        temp_id = data.get('temp_id')
        otp = data.get('otp')
        try:
            record = HelperPasswordResetOTP.objects.get(temp_id=temp_id)
        except HelperPasswordResetOTP.DoesNotExist:
            raise serializers.ValidationError("Invalid temp_id")

        if record.otp != otp:
            raise serializers.ValidationError("Incorrect OTP")
        if record.expires_at < timezone.now():
            raise serializers.ValidationError("OTP expired")

        return data

    def create(self, validated_data):
        record = HelperPasswordResetOTP.objects.get(temp_id=validated_data['temp_id'])
        record.is_verified = True
        record.save()
        return record

class HelperPasswordResetSerializer(serializers.Serializer):
    temp_id = serializers.UUIDField()
    new_password = serializers.CharField(min_length=8, write_only=True)

    def validate(self, data):
        temp_id = data.get('temp_id')
        try:
            record = HelperPasswordResetOTP.objects.get(temp_id=temp_id)
            if not record.is_verified:
                raise serializers.ValidationError("OTP not verified yet")
            if record.expires_at < timezone.now():
                raise serializers.ValidationError("OTP session expired")
            return data
        except HelperPasswordResetOTP.DoesNotExist:
            raise serializers.ValidationError("Invalid temp_id")

    def create(self, validated_data):
        record = HelperPasswordResetOTP.objects.get(temp_id=validated_data['temp_id'])
        helper = Helper.objects.get(email=record.email)
        
        # Update helper password
        helper.password = make_password(validated_data['new_password'])
        helper.save()

        # Delete OTP record
        record.delete()

        return helper

class HelperResendOTPSerializer(serializers.Serializer):
    temp_id = serializers.UUIDField()

    def validate(self, data):
        temp_id = data.get('temp_id')
        try:
            record = HelperOTP.objects.get(temp_id=temp_id)
            return data
        except HelperOTP.DoesNotExist:
            raise serializers.ValidationError("Invalid registration token")

    def create(self, validated_data):
        temp_id = validated_data.get('temp_id')
        record = HelperOTP.objects.get(temp_id=temp_id)
        
        # Generate new OTP
        otp = str(random.randint(100000, 999999))
        
        # Send new OTP
        send_mail(
            subject='Your Helper Registration OTP Code (Resent)',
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

# NEW: Password Reset Resend OTP Serializer
class HelperPasswordResetResendOTPSerializer(serializers.Serializer):
    temp_id = serializers.UUIDField()

    def validate(self, data):
        temp_id = data.get('temp_id')
        try:
            record = HelperPasswordResetOTP.objects.get(temp_id=temp_id)
            return data
        except HelperPasswordResetOTP.DoesNotExist:
            raise serializers.ValidationError("Invalid password reset token")

    def create(self, validated_data):
        temp_id = validated_data.get('temp_id')
        record = HelperPasswordResetOTP.objects.get(temp_id=temp_id)
        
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