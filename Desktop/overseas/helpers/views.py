from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework.decorators import api_view, permission_classes
from .serializers import (
    HelperSendOTPSerializer, HelperVerifyOTPSerializer, 
    HelperJWTLoginSerializer, HelperSerializer,
    HelperPasswordResetSendOTPSerializer, HelperPasswordResetVerifyOTPSerializer, 
    HelperPasswordResetSerializer, HelperResendOTPSerializer, HelperPasswordResetResendOTPSerializer
)
from .models import Helper
from django.db.models import Q

class HelperSendOTPView(generics.CreateAPIView):
    serializer_class = HelperSendOTPSerializer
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

class HelperVerifyOTPView(generics.GenericAPIView):
    serializer_class = HelperVerifyOTPSerializer
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            return Response(serializer.validated_data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class HelperJWTLoginView(generics.GenericAPIView):
    serializer_class = HelperJWTLoginSerializer
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            return Response(serializer.validated_data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class HelperPasswordResetSendOTPView(generics.CreateAPIView):
    serializer_class = HelperPasswordResetSendOTPSerializer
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

class HelperPasswordResetVerifyOTPView(generics.GenericAPIView):
    serializer_class = HelperPasswordResetVerifyOTPSerializer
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

class HelperPasswordResetView(generics.GenericAPIView):
    serializer_class = HelperPasswordResetSerializer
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

class HelperResendOTPView(generics.GenericAPIView):
    serializer_class = HelperResendOTPSerializer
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

# NEW: Password Reset Resend OTP View
class HelperPasswordResetResendOTPView(generics.GenericAPIView):
    serializer_class = HelperPasswordResetResendOTPSerializer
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
