from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication
from django.db.models import Count, Sum, Q
from app.models.interaction import Interaction
from app.models.scam import ScamRecord
from app.models.contact import Contact
from app.models.user import User
from django.utils import timezone
from datetime import timedelta

class DashboardView(APIView):
    permission_classes = (IsAuthenticated,)
    authentication_classes = (JWTAuthentication,)

    def get(self, request):
        user = request.user
        today = timezone.now().date()

        recent = Interaction.objects.filter(user=user).order_by('-created_at')[:5]
        recent_data = [
            {
                "contact_phone": i.contact_phone,
                "interaction_type": i.interaction_type,
                "duration": i.duration_seconds,
                "is_incoming": i.is_incoming,
                "timestamp": i.created_at.isoformat()
            }
            for i in recent
        ]

        week_ago = today - timedelta(days=7)
        top_contacts = (
            Interaction.objects.filter(user=user, created_at__date__gte=week_ago)
            .values('contact_phone')
            .annotate(count=Count('id'), total_duration=Sum('duration_seconds'))
            .order_by('-count')[:5]
        )
        top_contacts_data = [
            {
                "contact_phone": c['contact_phone'],
                "call_count": c['count'],
                "total_duration": c['total_duration'] or 0
            }
            for c in top_contacts
        ]

        spam_count = ScamRecord.objects.filter(reported_by=user).count()
        spam_phones = ScamRecord.objects.values_list('phone_number', flat=True).distinct()
        spam_in_contacts = Contact.objects.filter(
            created_by=user, phone_number__in=spam_phones
        ).count()

        return Response({
            "recent_interactions": recent_data,
            "top_contacts_last_7_days": top_contacts_data,
            "spam_stats": {
                "reported_by_you": spam_count,
                "spam_in_your_contacts": spam_in_contacts
            }
        })