from rest_framework.response import Response
from app.models.user import User
from app.models.contact import Contact
from django.db.models import Q, Value
from app.serializers import output
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework_simplejwt.authentication import JWTAuthentication
from django.core.paginator import Paginator
from app.serializers.output import SearchOutputSerializer

def get_query_type(query):
    query_type_map = {
        'phone_number': lambda q: q[0].isdigit(),
        'name': lambda q: not q[0].isdigit()
    }
    try:
        for query_type, condition in query_type_map.items():
            if condition(query):
                return query_type
    except Exception:
        return None


class SearchView(APIView):
    permission_classes = (IsAuthenticated,)
    authentication_classes = (JWTAuthentication,)

    def get(self, request):
        query = request.GET.get('q', '').strip()
        page = int(request.GET.get('page', 1))
        page_size = int(request.GET.get('page_size', 10))

        if not query:
            return Response({"error": "Query parameter 'q' is required."}, status=400)

        cleaned_phone = ''.join(filter(str.isdigit, query))
        if len(cleaned_phone) == 10:
            cleaned_phone = cleaned_phone
        elif len(cleaned_phone) == 12 and cleaned_phone.startswith('91'):
            cleaned_phone = cleaned_phone[2:]
        else:
            cleaned_phone = None

        results = []

        if cleaned_phone:
            phone_matches = list(User.objects.filter(phone_number=cleaned_phone)) + \
                           list(Contact.objects.filter(phone_number=cleaned_phone))
            results.extend(phone_matches)

        name_starts = list(User.objects.filter(
            Q(first_name__istartswith=query) | Q(last_name__istartswith=query)
        )) + list(Contact.objects.filter(
            Q(first_name__istartswith=query) | Q(last_name__istartswith=query)
        ))

        name_contains = list(User.objects.filter(
            Q(first_name__icontains=query) | Q(last_name__icontains=query)
        ).exclude(
            Q(first_name__istartswith=query) | Q(last_name__istartswith=query)
        )) + list(Contact.objects.filter(
            Q(first_name__icontains=query) | Q(last_name__icontains=query)
        ).exclude(
            Q(first_name__istartswith=query) | Q(last_name__istartswith=query)
        ))

        all_results = results + name_starts + name_contains

        seen = set()
        unique_results = []
        for obj in all_results:
            obj_id = (obj.__class__.__name__, obj.id)
            if obj_id not in seen:
                seen.add(obj_id)
                unique_results.append(obj)

        paginator = Paginator(unique_results, page_size)
        page_obj = paginator.get_page(page)

        serializer = SearchOutputSerializer(page_obj.object_list, many=True)
        return Response({
            "count": paginator.count,
            "page": page,
            "page_size": page_size,
            "results": serializer.data
        })

class SearchDetailsView(APIView):
    permission_classes = (IsAuthenticated,)
    authentication_classes = (JWTAuthentication,)
    output_user_serializer_class = output.SearchDetailsUserOutputSerializer
    output_contact_serializer_class = output.ContactOutputSerializer

    def get(self, request, id):
        user = User.objects.get(id=id)
        if user:
            is_contact_of_user = user.created_contacts.filter(created_by=request.user).exists()
            if is_contact_of_user:
                user.email = None

            output_serializer = self.output_user_serializer_class(user)
            return Response(output_serializer.data)
        else:
            contact = Contact.objects.get(id=id)        
            output_serializer = self.output_contact_serializer_class(contact)
            return Response(output_serializer.data)