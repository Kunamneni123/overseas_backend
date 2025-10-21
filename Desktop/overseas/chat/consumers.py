# import json
# from channels.generic.websocket import AsyncWebsocketConsumer
# from channels.db import database_sync_to_async
# from .models import Message
# from seas.models import User
# from helpers.models import Helper
# from django.core.exceptions import ObjectDoesNotExist
# from django.contrib.auth import get_user_model

# User = get_user_model()
# class ChatConsumer(AsyncWebsocketConsumer):
#     async def connect(self):
#         self.room_name = self.scope['url_route']['kwargs']['room_name']
#         self.room_group_name = f'chat_{self.room_name}'

#         # Parse room_name like 'user1_helper2'
#         try:
#             parts = self.room_name.split("_")
#             if len(parts) != 2:
#                 await self.close()
#                 return

#             user_part, helper_part = parts
#             if not user_part.startswith("user") or not helper_part.startswith("helper"):
#                 await self.close()
#                 return

#             self.user_id = int(user_part.replace("user", ""))
#             self.helper_id = int(helper_part.replace("helper", ""))

#             # Validate participants exist
#             if not await self.validate_participants():
#                 await self.close()
#                 return

#             # Validate current client is participant
#             current_user = self.scope.get("user")
#             current_helper = self.scope.get("helper")

#             if current_user and current_user.id != self.user_id:
#                 await self.close()
#                 return
#             elif current_helper and current_helper.id != self.helper_id:
#                 await self.close()
#                 return
#             elif not current_user and not current_helper:
#                 await self.close()
#                 return

#             await self.channel_layer.group_add(
#                 self.room_group_name,
#                 self.channel_name
#             )
#             await self.accept()

#         except (ValueError, AttributeError):
#             await self.close()

#     async def disconnect(self, close_code):
#         await self.channel_layer.group_discard(
#             self.room_group_name,
#             self.channel_name
#         )

#     async def receive(self, text_data):
#         try:
#             data = json.loads(text_data)
#             message = data['message']
            
#             # Validate sender
#             current_user = self.scope.get("user")
#             current_helper = self.scope.get("helper")
            
#             if current_user:
#                 sender_id = current_user.id
#                 receiver_id = self.helper_id
#                 message_type = 'USER_TO_HELPER'
#             else:
#                 sender_id = current_helper.id
#                 receiver_id = self.user_id
#                 message_type = 'HELPER_TO_USER'

#             # Save and broadcast message
#             saved_message = await self.save_message(sender_id, receiver_id, message, message_type)
            
#             await self.channel_layer.group_send(
#                 self.room_group_name,
#                 {
#                     'type': 'chat_message',
#                     'message': {
#                         'id': saved_message.id,
#                         'sender_id': sender_id,
#                         'receiver_id': receiver_id,
#                         'text': message,
#                         'timestamp': saved_message.timestamp.isoformat(),
#                         'message_type': message_type
#                     }
#                 }
#             )
#         except json.JSONDecodeError:
#             await self.close()
#         except KeyError:
#             await self.close()

#     async def chat_message(self, event):
#         message = event['message']
#         await self.send(text_data=json.dumps(message))

#     @database_sync_to_async
#     def save_message(self, sender_id, receiver_id, text, message_type):
#         return Message.objects.create(
#             sender_id=sender_id,
#             receiver_id=receiver_id,
#             text=text,
#             message_type=message_type
#         )

#     @database_sync_to_async
#     def validate_participants(self):
#         try:
#             User.objects.get(id=self.user_id)
#             Helper.objects.get(id=self.helper_id)
#             return True
#         except ObjectDoesNotExist:
#             return False

# Add this import at the top
from .models import ConnectionRequest

# Update the connect method to check for an accepted connection
class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_name = self.scope['url_route']['kwargs']['room_name']
        self.room_group_name = f'chat_{self.room_name}'

        # Parse room_name like 'user1_helper2'
        try:
            parts = self.room_name.split("_")
            if len(parts) != 2:
                await self.close()
                return

            user_part, helper_part = parts
            if not user_part.startswith("user") or not helper_part.startswith("helper"):
                await self.close()
                return

            self.user_id = int(user_part.replace("user", ""))
            self.helper_id = int(helper_part.replace("helper", ""))

            # Validate participants exist
            if not await self.validate_participants():
                await self.close()
                return
                
            # Check if there's an accepted connection request
            if not await self.validate_connection():
                await self.close()
                return

            # Validate current client is participant
            current_user = self.scope.get("user")
            current_helper = self.scope.get("helper")

            if current_user and current_user.id != self.user_id:
                await self.close()
                return
            elif current_helper and current_helper.id != self.helper_id:
                await self.close()
                return
            elif not current_user and not current_helper:
                await self.close()
                return

            await self.channel_layer.group_add(
                self.room_group_name,
                self.channel_name
            )
            await self.accept()

        except (ValueError, AttributeError):
            await self.close()
            
    # Add this new method to validate connection
    @database_sync_to_async
    def validate_connection(self):
        try:
            connection = ConnectionRequest.objects.get(
                user_id=self.user_id,
                helper_id=self.helper_id
            )
            return connection.status == 'ACCEPTED'
        except ConnectionRequest.DoesNotExist:
            return False