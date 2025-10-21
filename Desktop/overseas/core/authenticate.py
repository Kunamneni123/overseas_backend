# Create a new file: authentication.py in your app

from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken
from helpers.models import Helper
from django.contrib.auth.models import User

User = get_user_model()

class CustomJWTAuthentication(JWTAuthentication):
    def get_user(self, validated_token):
        """
        Override to handle both User and Helper authentication
        """
        try:
            # Check if it's a helper token
            if 'helper_id' in validated_token:
                helper_id = validated_token['helper_id']
                return Helper.objects.get(id=helper_id)
            
            # Otherwise, treat as regular user token
            user_id = validated_token['user_id']
            return User.objects.get(id=user_id)
            
        except (Helper.DoesNotExist, User.DoesNotExist):
            raise InvalidToken('User/Helper not found')


# Alternative: Custom permission class
from rest_framework.permissions import BasePermission

class IsHelperAuthenticated(BasePermission):
    """
    Custom permission for helper authentication
    """
    def has_permission(self, request, view):
        # For now, just check if Authorization header exists
        auth_header = request.META.get('HTTP_AUTHORIZATION')
        if not auth_header:
            return False
            
        try:
            # Basic token validation (you can enhance this)
            token = auth_header.split(' ')[1]  # Bearer <token>
            
            # Decode and validate token here
            from rest_framework_simplejwt.tokens import UntypedToken
            from rest_framework_simplejwt.exceptions import InvalidToken
            from jwt import decode as jwt_decode
            from django.conf import settings
            
            # Validate token
            UntypedToken(token)
            
            # Decode to check if it's a helper token
            decoded_token = jwt_decode(
                token, 
                settings.SECRET_KEY, 
                algorithms=["HS256"]
            )
            
            if 'helper_id' in decoded_token:
                # Store helper info in request for use in view
                request.helper_id = decoded_token.get('helper_id')
                request.helper_email = decoded_token.get('email')
                return True
                
            return False
            
        except (InvalidToken, Exception):
            return False


