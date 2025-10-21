# from rest_framework import serializers
# from .models import Message

# class MessageSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = Message
#         fields = ['id', 'sender_id', 'receiver_id', 'text', 'timestamp', 'is_read', 'message_type']

from rest_framework import serializers
from .models import Message, ConnectionRequest

# Existing MessageSerializer
class MessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = '__all__'

# New ConnectionRequestSerializer
class ConnectionRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = ConnectionRequest
        fields = '__all__'