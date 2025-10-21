import jwt
from django.conf import settings
from channels.middleware import BaseMiddleware
from urllib.parse import parse_qs
from channels.db import database_sync_to_async
from django.contrib.auth import get_user_model
from helpers.models import Helper   # Updated import path


User = get_user_model()

class JWTAuthMiddleware(BaseMiddleware):
    async def __call__(self, scope, receive, send):
        query_string = scope["query_string"].decode()
        query_params = parse_qs(query_string)
        token = None

        if "token" in query_params:
            token = query_params["token"][0]

        if token:
            try:
                payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
                user_type = payload.get("role")  # this is correct

                if user_type == "user":
                    user_id = payload.get("user_id")
                    user = await self.get_user(user_id)
                    scope["user"] = user
                elif user_type == "helper":
                    helper_id = payload.get("helper_id")  # Changed from user_id to helper_id
                    helper = await self.get_helper(helper_id)
                    scope["helper"] = helper

            except jwt.ExpiredSignatureError:
                scope["user"] = None
            except jwt.InvalidTokenError:
                scope["user"] = None

        return await super().__call__(scope, receive, send)

    @database_sync_to_async
    def get_user(self, user_id):
        try:
            return User.objects.get(id=user_id)
        except User.DoesNotExist:
            return None

    @database_sync_to_async
    def get_helper(self, helper_id):
        try:
            return Helper.objects.get(id=helper_id)
        except Helper.DoesNotExist:
            return None
