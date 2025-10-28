from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from app.serializers.input.user import CreateUserInputSerializer, LoginUserInputSerializer
from app.models.user import User
from django.db import transaction

class CreateUser(APIView):
    permission_classes = (AllowAny,)
    input_serializer_class = CreateUserInputSerializer

    def post(self, request):
        serializer = self.input_serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = User.objects.create_user(
            phone_number=serializer.validated_data['phone_number'],
            password=serializer.validated_data['password'],
            first_name=serializer.validated_data['first_name'],
            last_name=serializer.validated_data.get('last_name', ''),
            email=serializer.validated_data.get('email')
        )
        refresh = RefreshToken.for_user(user)
        return Response({
            'user': {
                'id': str(user.id),
                'first_name': user.first_name,
                'last_name': user.last_name,
                'full_name': user.get_full_name(),
                'phone_number': user.phone_number,
            },
            'access_token': str(refresh.access_token),
            'refresh_token': str(refresh)
        }, status=201)

class LoginUser(APIView):
    permission_classes = (AllowAny,)
    input_serializer_class = LoginUserInputSerializer

    def post(self, request):
        serializer = self.input_serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        phone = serializer.validated_data['phone_number']
        password = serializer.validated_data['password']
        first_name = serializer.validated_data.get('first_name', 'User')

        with transaction.atomic():
            try:
                user = User.objects.get(phone_number=phone)
                if not user.check_password(password):
                    return Response({"error": "Invalid password."}, status=400)
                status_code = 200
            except User.DoesNotExist:
                user = User.objects.create_user(
                    phone_number=phone,
                    password=password,
                    first_name=first_name,
                    last_name=""
                )
                status_code = 201

            refresh = RefreshToken.for_user(user)
            return Response({
                'user': {
                    'id': str(user.id),
                    'first_name': user.first_name,
                    'last_name': user.last_name,
                    'full_name': user.get_full_name(),
                    'phone_number': user.phone_number,
                },
                'access_token': str(refresh.access_token),
                'refresh_token': str(refresh)
            }, status=status_code)