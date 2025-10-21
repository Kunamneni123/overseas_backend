from django.contrib import admin
from .models import Helper, HelperOTP, HelperPasswordResetOTP

admin.site.register(Helper)
admin.site.register(HelperOTP)
admin.site.register(HelperPasswordResetOTP)
