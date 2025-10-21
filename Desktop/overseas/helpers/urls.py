from django.urls import path
from .views import (
    HelperSendOTPView, HelperVerifyOTPView, HelperJWTLoginView,
    HelperPasswordResetSendOTPView, HelperPasswordResetVerifyOTPView, HelperPasswordResetView,
    HelperResendOTPView, HelperPasswordResetResendOTPView
)

urlpatterns = [
    path('send-otp/', HelperSendOTPView.as_view(), name='helper_send_otp'),
    path('verify-otp/', HelperVerifyOTPView.as_view(), name='helper_verify_otp'),
    path('resend-otp/', HelperResendOTPView.as_view(), name='helper_resend_otp'),  # New endpoint
    path('login/', HelperJWTLoginView.as_view(), name='helper_jwt_login'),
    path('password-reset/send-otp/', HelperPasswordResetSendOTPView.as_view(), name='helper-password-reset-send-otp'),
    path('password-reset/verify-otp/', HelperPasswordResetVerifyOTPView.as_view(), name='helper-password-reset-verify-otp'),
    path('password-reset/reset/', HelperPasswordResetView.as_view(), name='helper-password-reset'),
    path('password-reset/resend-otp/', HelperPasswordResetResendOTPView.as_view(), name='helper-password-reset-resend-otp'),  # NEW endpoint
]