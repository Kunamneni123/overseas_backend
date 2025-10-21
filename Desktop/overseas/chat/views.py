from rest_framework import status
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from django.db.models import Q
from .models import Message
from .serializers import MessageSerializer
from seas.models import User
from helpers.models import Helper
from .models import ConnectionRequest
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework import status

@api_view(['GET'])
@permission_classes([AllowAny])
def get_helper_messages(request, helper_id):
    """
    Get all messages for a particular helper.
    """
    try:
        helper = Helper.objects.get(id=helper_id)
        messages = Message.objects.filter(
            Q(sender_id=helper_id) | Q(receiver_id=helper_id)
        ).order_by('timestamp')
        
        serializer = MessageSerializer(messages, many=True)
        
        return Response({
            'status': 'success',
            'helper_id': helper_id,
            'helper_name': helper.name,
            'helper_email': helper.email,
            'message_count': messages.count(),
            'messages': serializer.data
        }, status=status.HTTP_200_OK)
        
    except Helper.DoesNotExist:
        return Response({
            'status': 'error',
            'message': 'Helper not found'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({
            'status': 'error',
            'message': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([AllowAny])
def get_helper_conversations(request, helper_id):
    """
    Get all conversations for a particular helper, grouped by users.
    """
    try:
        helper = Helper.objects.get(id=helper_id)
        
        sent_to_users = Message.objects.filter(
            sender_id=helper_id, 
            message_type='HELPER_TO_USER'
        ).values_list('receiver_id', flat=True).distinct()
        
        received_from_users = Message.objects.filter(
            receiver_id=helper_id, 
            message_type='USER_TO_HELPER'
        ).values_list('sender_id', flat=True).distinct()
        
        user_ids = set(list(sent_to_users) + list(received_from_users))
        conversations = []
        
        for user_id in user_ids:
            messages = Message.objects.filter(
                (Q(sender_id=helper_id) & Q(receiver_id=user_id)) |
                (Q(sender_id=user_id) & Q(receiver_id=helper_id))
            ).order_by('timestamp')
            
            try:
                user = User.objects.get(id=user_id)
                user_name = user.name
                user_email = user.email
            except User.DoesNotExist:
                user_name = f"User {user_id}"
                user_email = "unknown"
            
            conversations.append({
                'user_id': user_id,
                'user_name': user_name,
                'user_email': user_email,
                'message_count': messages.count(),
                'last_message': MessageSerializer(messages.last()).data if messages.exists() else None,
                'messages': MessageSerializer(messages, many=True).data
            })
        
        return Response({
            'status': 'success',
            'helper_id': helper_id,
            'helper_name': helper.name,
            'helper_email': helper.email,
            'total_conversations': len(conversations),
            'conversations': conversations
        }, status=status.HTTP_200_OK)
        
    except Helper.DoesNotExist:
        return Response({
            'status': 'error',
            'message': 'Helper not found'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({
            'status': 'error',
            'message': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# Add these imports at the top
from .models import ConnectionRequest
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework import status

# Add these new views

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def send_connection_request(request):
    """
    Send a connection request from user to helper or vice versa
    """
    try:
        # Get the sender and receiver IDs from the request
        sender_type = request.data.get('sender_type')  # 'user' or 'helper'
        sender_id = request.data.get('sender_id')
        receiver_id = request.data.get('receiver_id')
        message = request.data.get('message', '')
        
        # Validate sender type
        if sender_type not in ['user', 'helper']:
            return Response({
                'status': 'error',
                'message': 'Invalid sender type. Must be "user" or "helper"'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Set user_id and helper_id based on sender type
        if sender_type == 'user':
            user_id = sender_id
            helper_id = receiver_id
        else:  # sender_type == 'helper'
            user_id = receiver_id
            helper_id = sender_id
        
        # Check if a connection request already exists
        existing_request = ConnectionRequest.objects.filter(user_id=user_id, helper_id=helper_id).first()
        if existing_request:
            return Response({
                'status': 'error',
                'message': 'A connection request already exists',
                'request': {
                    'id': existing_request.id,
                    'status': existing_request.status,
                    'created_at': existing_request.created_at
                }
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Create a new connection request
        connection_request = ConnectionRequest.objects.create(
            user_id=user_id,
            helper_id=helper_id,
            message=message
        )
        
        return Response({
            'status': 'success',
            'message': 'Connection request sent successfully',
            'request_id': connection_request.id
        }, status=status.HTTP_201_CREATED)
        
    except Exception as e:
        return Response({
            'status': 'error',
            'message': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def respond_to_connection_request(request, request_id):
    """
    Accept or reject a connection request
    """
    try:
        # Get the connection request
        connection_request = ConnectionRequest.objects.get(id=request_id)
        
        # Get the response from the request data
        response = request.data.get('response')  # 'accept' or 'reject'
        
        if response not in ['accept', 'reject']:
            return Response({
                'status': 'error',
                'message': 'Invalid response. Must be "accept" or "reject"'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Update the connection request status
        if response == 'accept':
            connection_request.status = 'ACCEPTED'
        else:  # response == 'reject'
            connection_request.status = 'REJECTED'
        
        connection_request.save()
        
        return Response({
            'status': 'success',
            'message': f'Connection request {connection_request.status.lower()}',
            'request': {
                'id': connection_request.id,
                'status': connection_request.status
            }
        }, status=status.HTTP_200_OK)
        
    except ConnectionRequest.DoesNotExist:
        return Response({
            'status': 'error',
            'message': 'Connection request not found'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({
            'status': 'error',
            'message': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_connection_requests(request):
    """
    Get all connection requests for a user or helper
    """
    try:
        user_type = request.query_params.get('type')  # 'user' or 'helper'
        user_id = request.query_params.get('id')
        
        if user_type not in ['user', 'helper']:
            return Response({
                'status': 'error',
                'message': 'Invalid user type. Must be "user" or "helper"'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Get connection requests based on user type
        if user_type == 'user':
            connection_requests = ConnectionRequest.objects.filter(user_id=user_id)
        else:  # user_type == 'helper'
            connection_requests = ConnectionRequest.objects.filter(helper_id=user_id)
        
        # Format the response
        requests_data = [{
            'id': req.id,
            'user_id': req.user_id,
            'helper_id': req.helper_id,
            'status': req.status,
            'message': req.message,
            'created_at': req.created_at,
            'updated_at': req.updated_at
        } for req in connection_requests]
        
        return Response({
            'status': 'success',
            'count': len(requests_data),
            'requests': requests_data
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({
            'status': 'error',
            'message': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
















        
