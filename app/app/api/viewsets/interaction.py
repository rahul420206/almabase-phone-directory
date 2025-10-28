from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication
from app.serializers.input.interaction import CreateInteractionInputSerializer
from app.models.interaction import Interaction
from django.db import transaction

class LogInteraction(APIView):
    permission_classes = (IsAuthenticated,)
    authentication_classes = (JWTAuthentication,)

    def post(self, request):
        serializer = CreateInteractionInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = request.user

        with transaction.atomic():
            interaction = Interaction.objects.create(
                user=user,
                **serializer.validated_data
            )

        return Response({
            "id": str(interaction.id),
            "contact_phone": interaction.contact_phone,
            "interaction_type": interaction.interaction_type,
            "created_at": interaction.created_at.isoformat()
        }, status=201)