from rest_framework import serializers
import re

class CreateContactInputSerializer(serializers.Serializer):
    first_name = serializers.CharField(required=True, max_length=30)
    last_name = serializers.CharField(required=False, allow_blank=True, max_length=30)
    phone_number = serializers.CharField(required=True)

    def validate_phone_number(self, value):
        cleaned = re.sub(r'\D', '', value)
        if len(cleaned) == 10:
            return cleaned
        elif len(cleaned) == 12 and cleaned.startswith('91'):
            return cleaned[2:] 
        else:
            raise serializers.ValidationError("Phone number must be 10 digits (with or without +91).")