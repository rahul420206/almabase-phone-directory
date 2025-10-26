from django.db import models
from app.mixins import TimeStampModelMixin
import uuid

class Interaction(TimeStampModelMixin):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey('User', on_delete=models.CASCADE, related_name='interactions')
    contact_phone = models.CharField(max_length=10) 
    interaction_type = models.CharField(
        max_length=20,
        choices=[
            ('call', 'Call'),
            ('message', 'Message'),
            ('missed_call', 'Missed Call'),
        ]
    )
    duration_seconds = models.PositiveIntegerField(null=True, blank=True) 
    is_incoming = models.BooleanField(default=False)

    class Meta:
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['contact_phone']),
        ]
        constraints = [
            models.CheckConstraint(
                check=models.Q(duration_seconds__gte=0) | models.Q(duration_seconds__isnull=True),
                name='duration_non_negative'
            )
        ]