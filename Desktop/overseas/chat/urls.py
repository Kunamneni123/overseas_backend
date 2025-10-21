from django.urls import path
from . import views

urlpatterns = [
    # Existing URL patterns
    path('messages/helper/<int:helper_id>/', views.get_helper_messages, name='get_helper_messages'),
    path('conversations/helper/<int:helper_id>/', views.get_helper_conversations, name='get_helper_conversations'),
    
    # New URL patterns for connection requests
    path('connection/request/', views.send_connection_request, name='send_connection_request'),
    path('connection/respond/<int:request_id>/', views.respond_to_connection_request, name='respond_to_connection_request'),
    path('connection/requests/', views.get_connection_requests, name='get_connection_requests'),
]