from rest_framework import serializers
from app.models.user import User
from app.models.contact import Contact
from app.models.scam import ScamRecord

class SearchOutputSerializer(serializers.ModelSerializer):
    type = serializers.SerializerMethodField()
    full_name = serializers.SerializerMethodField()
    is_spam = serializers.SerializerMethodField()

    class Meta:
        fields = ('id', 'type', 'full_name', 'phone_number', 'is_spam')

    def to_representation(self, instance):
        # This handles both User and Contact
        if isinstance(instance, User):
            self.Meta.model = User
        else:
            self.Meta.model = Contact
        return super().to_representation(instance)

    def get_type(self, obj):
        return "user" if isinstance(obj, User) else "contact"

    def get_full_name(self, obj):
        return obj.get_full_name()

    def get_is_spam(self, obj):
        return ScamRecord.objects.filter(phone_number=obj.phone_number).exists()
    
class SearchDetailsUserOutputSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()
    spammed_by_count = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = (
            'id', 
            'first_name', 
            'last_name', 
            'full_name', 
            'spammed_by_count',
            'email', 
            'phone_number', 
        )

    def get_spammed_by_count(self, obj: User):
        return ScamRecord.objects.filter(phone_number=obj.phone_number).count()

    def get_full_name(self, obj: User):
        return obj.get_full_name()
