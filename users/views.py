import requests
from django.conf import settings
from django.contrib.auth import get_user_model
from rest_framework import status, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from .serializers import UserMeSerializer, RegisterSerializer

User = get_user_model()

def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }

class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response(UserMeSerializer(user).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class GoogleAuthUrlView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        client_id = getattr(settings, 'GOOGLE_CLIENT_ID', '')
        redirect_uri = "http://127.0.0.1:8000/api/users/google/callback/"
        scope = "https://www.googleapis.com/auth/userinfo.email https://www.googleapis.com/auth/userinfo.profile"
        
        auth_url = f"https://accounts.google.com/o/oauth2/v2/auth?client_id={client_id}&redirect_uri={redirect_uri}&response_type=code&scope={scope}"
        return Response({'auth_url': auth_url})

class GoogleCallbackView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        code = request.GET.get('code')
        if not code:
            return Response({'error': 'Код подтверждения от Google отсутствует'}, status=status.HTTP_400_BAD_REQUEST)

        token_url = "https://oauth2.googleapis.com/token"
        data = {
            'code': code,
            'client_id': settings.GOOGLE_CLIENT_ID,
            'client_secret': settings.GOOGLE_CLIENT_SECRET,
            'redirect_uri': "http://127.0.0.1:8000/api/users/google/callback/",
            'grant_type': 'authorization_code'
        }
        
        token_res = requests.post(token_url, data=data).json()
        google_access_token = token_res.get('access_token')

        if not google_access_token:
            return Response({'error': 'Не удалось получить доступ от Google'}, status=status.HTTP_400_BAD_REQUEST)

        user_info_url = "https://www.googleapis.com/oauth2/v2/userinfo"
        headers = {'Authorization': f'Bearer {google_access_token}'}
        user_info = requests.get(user_info_url, headers=headers).json()

        email = user_info.get('email')
        google_id = user_info.get('id')
        avatar = user_info.get('picture')

        user, created = User.objects.get_or_create(
            email=email,
            defaults={
                'google_id': google_id,
                'avatar': avatar,
                'role': 'visitor'
            }
        )

        if not created and not user.google_id:
            user.google_id = google_id
            user.avatar = avatar
            user.save()

        tokens = get_tokens_for_user(user)
        return Response({
            'user': UserMeSerializer(user).data,
            'tokens': tokens
        })

class UserMeView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        serializer = UserMeSerializer(request.user)
        return Response(serializer.data)
