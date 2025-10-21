# from django.db import models

# class Message(models.Model):
#     sender_id = models.IntegerField()
#     receiver_id = models.IntegerField()
#     text = models.TextField()
#     timestamp = models.DateTimeField(auto_now_add=True)
#     is_read = models.BooleanField(default=False)
#     message_type = models.CharField(max_length=20, null=True, choices=[
#         ('USER_TO_HELPER', 'User to Helper'),
#         ('HELPER_TO_USER', 'Helper to User')
#     ])

#     class Meta:
#         ordering = ['timestamp']

#     def __str__(self):
#         return f"{self.sender_id} -> {self.receiver_id}: {self.text[:20]}"

from django.db import models
from django.utils import timezone
from django.core.exceptions import ValidationError

class Message(models.Model):
    MESSAGE_TYPE_CHOICES = [
        ('USER_TO_HELPER', 'User to Helper'),
        ('HELPER_TO_USER', 'Helper to User')
    ]
    
    sender_id = models.IntegerField()
    receiver_id = models.IntegerField()
    text = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)
    message_type = models.CharField(
        max_length=20, 
        choices=MESSAGE_TYPE_CHOICES,
        null=False,
        blank=False
    )
    
    # Add connection reference for security
    connection_request = models.ForeignKey(
        'ConnectionRequest', 
        on_delete=models.CASCADE,
        related_name='messages',
        null=True,
        blank=True
    )

    class Meta:
        ordering = ['timestamp']
        indexes = [
            models.Index(fields=['sender_id', 'receiver_id', 'timestamp']),
            models.Index(fields=['timestamp']),
        ]

    def __str__(self):
        return f"{self.sender_id} -> {self.receiver_id}: {self.text[:20]}"
    
    def clean(self):
        # Validate message type matches sender/receiver
        if self.message_type == 'USER_TO_HELPER':
            # Verify sender is user and receiver is helper
            from seas.models import User
            from helpers.models import Helper
            try:
                User.objects.get(id=self.sender_id)
                Helper.objects.get(id=self.receiver_id)
            except (User.DoesNotExist, Helper.DoesNotExist):
                raise ValidationError("Invalid sender or receiver for message type")
        elif self.message_type == 'HELPER_TO_USER':
            # Verify sender is helper and receiver is user
            from seas.models import User
            from helpers.models import Helper
            try:
                Helper.objects.get(id=self.sender_id)
                User.objects.get(id=self.receiver_id)
            except (User.DoesNotExist, Helper.DoesNotExist):
                raise ValidationError("Invalid sender or receiver for message type")

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)


class ConnectionRequest(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('ACCEPTED', 'Accepted'),
        ('REJECTED', 'Rejected'),
        ('CANCELLED', 'Cancelled')  # Added for user-initiated cancellation
    ]
    
    user_id = models.IntegerField()
    helper_id = models.IntegerField()
    status = models.CharField(
        max_length=10, 
        choices=STATUS_CHOICES, 
        default='PENDING'
    )
    message = models.TextField(
        blank=True, 
        null=True, 
        help_text="Optional message with the request"
    )
    
    # Who initiated the request
    initiated_by = models.CharField(
        max_length=10,
        choices=[('USER', 'User'), ('HELPER', 'Helper')],
        default='USER'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Track who responded and when
    responded_by = models.CharField(
        max_length=10,
        choices=[('USER', 'User'), ('HELPER', 'Helper')],
        null=True,
        blank=True
    )
    responded_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        unique_together = ['user_id', 'helper_id']
        indexes = [
            models.Index(fields=['user_id', 'status']),
            models.Index(fields=['helper_id', 'status']),
            models.Index(fields=['created_at']),
        ]
        
    def __str__(self):
        return f"User {self.user_id} -> Helper {self.helper_id}: {self.status}"
    
    @property
    def is_active(self):
        """Check if connection is active (accepted)"""
        return self.status == 'ACCEPTED'
    
    @property
    def can_chat(self):
        """Check if participants can chat"""
        return self.is_active
    
    @property
    def is_pending(self):
        """Check if request is still pending"""
        return self.status == 'PENDING'
    
    def accept(self, responded_by_type):
        """Accept the connection request"""
        if self.status != 'PENDING':
            raise ValidationError("Only pending requests can be accepted")
        
        self.status = 'ACCEPTED'
        self.responded_by = responded_by_type
        self.responded_at = timezone.now()
        self.save()
    
    def reject(self, responded_by_type):
        """Reject the connection request"""
        if self.status != 'PENDING':
            raise ValidationError("Only pending requests can be rejected")
        
        self.status = 'REJECTED'
        self.responded_by = responded_by_type
        self.responded_at = timezone.now()
        self.save()
    
    def cancel(self):
        """Cancel the connection request (only by initiator)"""
        if self.status != 'PENDING':
            raise ValidationError("Only pending requests can be cancelled")
        
        self.status = 'CANCELLED'
        self.responded_at = timezone.now()
        self.save()
    
    def clean(self):
        # Validate that user and helper exist
        from seas.models import User
        from helpers.models import Helper
        
        try:
            User.objects.get(id=self.user_id)
        except User.DoesNotExist:
            raise ValidationError(f"User with id {self.user_id} does not exist")
        
        try:
            Helper.objects.get(id=self.helper_id)
        except Helper.DoesNotExist:
            raise ValidationError(f"Helper with id {self.helper_id} does not exist")
        
        # Validate that user and helper are different entities
        if self.user_id == self.helper_id:
            raise ValidationError("User and Helper cannot be the same")
    
    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)