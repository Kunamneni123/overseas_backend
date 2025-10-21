from django.urls import path
from .views import RegisterSendOTPView, VerifyOTPView, ResendOTPView, UserJWTLoginView, UserPasswordResetSendOTPView, UserPasswordResetVerifyOTPView, UserPasswordResetView, UserPasswordResetResendOTPView
from . import views


urlpatterns = [
    path('register/send-otp/', RegisterSendOTPView.as_view(), name='register_send_otp'),
    path('register/verify-otp/', VerifyOTPView.as_view(), name='verify_otp'),
    path('register/resend-otp/', ResendOTPView.as_view(), name='resend_otp'),  # New endpoint
    path('user/login/', UserJWTLoginView.as_view(), name='user_jwt_login'),
    path('user/password-reset/send-otp/', UserPasswordResetSendOTPView.as_view(), name='user-password-reset-send-otp'),
    path('user/password-reset/verify-otp/', UserPasswordResetVerifyOTPView.as_view(), name='user-password-reset-verify-otp'),
    path('user/password-reset/resend-otp/', UserPasswordResetResendOTPView.as_view(), name='user-password-reset-resend-otp'),  # NEW endpoint
    path('user/password-reset/reset/', UserPasswordResetView.as_view(), name='user-password-reset'),
]
