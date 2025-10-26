from rest_framework import serializers
import re

def normalize_phone(phone: str) -> str:
    cleaned = re.sub(r'\D', '', phone)
    if len(cleaned) == 10:
        return cleaned
    elif len(cleaned) == 12 and cleaned.startswith('91'):
        return cleaned[2:]
    raise serializers.ValidationError("Invalid phone number")

class CreateInteractionInputSerializer(serializers.Serializer):
    contact_phone = serializers.CharField(required=True)
    interaction_type = serializers.ChoiceField(
        choices=['call', 'message', 'missed_call'], required=True
    )
    duration_seconds = serializers.IntegerField(required=False, min_value=0, allow_null=True)
    is_incoming = serializers.BooleanField(default=False)

    def validate_contact_phone(self, value):
        return normalize_phone(value)