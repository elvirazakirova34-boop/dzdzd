from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .views import UserMeView, GoogleAuthUrlView, GoogleCallbackView, RegisterView

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', TokenObtainPairView.as_view(), name='login'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    
    path('me/', UserMeView.as_view(), name='user_me'),
    
    path('google/login/', GoogleAuthUrlView.as_view(), name='google_login_url'),
    path('google/callback/', GoogleCallbackView.as_view(), name='google_callback'),
]