from rest_framework import serializers
import re

class CreateScamRecordInputSerializer(serializers.Serializer):
    phone_number = serializers.CharField(required=True)
    description = serializers.CharField(required=False, allow_blank=True)

    def validate_phone_number(self, value):
        cleaned = re.sub(r'\D', '', value)
        if len(cleaned) == 10:
            return cleaned
        elif len(cleaned) == 12 and cleaned.startswith('91'):
            return cleaned[2:]
        else:
            raise serializers.ValidationError("Phone number must be 10 digits (with or without +91).")