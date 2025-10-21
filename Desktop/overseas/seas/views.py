from rest_framework import generics
from .serializers import RegistrationSendOTPSerializer, VerifyOTPSerializer,  UserJWTLoginSerializer, UserPasswordResetSendOTPSerializer, UserPasswordResetVerifyOTPSerializer, UserPasswordResetSerializer, ResendOTPSerializer, UserPasswordResetResendOTPSerializer
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny
from django.db.models import Q
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import generics
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from .models import User
from django.db.models import Q


class RegisterSendOTPView(generics.CreateAPIView):
    serializer_class = RegistrationSendOTPSerializer
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        obj = serializer.save()

        # Serialize the created object for response if needed
        data = self.get_serializer(obj).data

        # Return response with status message
        return Response({
            'status': 'success',
            'message': 'OTP sent successfully',
            'data': data
        }, status=status.HTTP_201_CREATED)


class VerifyOTPView(generics.GenericAPIView):
    serializer_class = VerifyOTPSerializer
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid(raise_exception=True):
            return Response(serializer.validated_data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserJWTLoginView(generics.GenericAPIView):
    serializer_class = UserJWTLoginSerializer
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            return Response(serializer.validated_data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ResendOTPView(generics.GenericAPIView):
    serializer_class = ResendOTPSerializer
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        record = serializer.save()
        
        return Response({
            'status': 'success',
            'message': 'OTP resent successfully',
            'temp_id': record.temp_id
        }, status=status.HTTP_200_OK)


class UserPasswordResetSendOTPView(generics.CreateAPIView):
    serializer_class = UserPasswordResetSendOTPSerializer
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        obj = serializer.save()

        return Response({
            'status': 'success',
            'message': 'Password reset OTP sent successfully',
            'temp_id': obj.temp_id
        }, status=status.HTTP_200_OK)

class UserPasswordResetVerifyOTPView(generics.GenericAPIView):
    serializer_class = UserPasswordResetVerifyOTPSerializer
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid(raise_exception=True):
            serializer.save()
            return Response({
                'status': 'success',
                'message': 'OTP verified successfully',
                'temp_id': serializer.validated_data['temp_id']
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class UserPasswordResetView(generics.GenericAPIView):
    serializer_class = UserPasswordResetSerializer
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid(raise_exception=True):
            serializer.save()
            return Response({
                'status': 'success',
                'message': 'Password reset successful'
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# NEW: User Password Reset Resend OTP View
class UserPasswordResetResendOTPView(generics.GenericAPIView):
    serializer_class = UserPasswordResetResendOTPSerializer
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        record = serializer.save()
        
        return Response({
            'status': 'success',
            'message': 'Password reset OTP resent successfully',
            'temp_id': record.temp_id
        }, status=status.HTTP_200_OK)