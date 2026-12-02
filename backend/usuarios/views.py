from rest_framework import permissions, serializers, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView

from .roles import rol_de


class LoginSerializer(TokenObtainPairSerializer):
    default_error_messages = {"no_active_account": "Usuario o contraseña incorrectos."}

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["username"] = user.username
        token["rol"] = rol_de(user)
        return token


class LoginView(TokenObtainPairView):
    """POST /api/auth/login/  {username, password} -> {access, refresh}. Único endpoint público junto a refresh."""

    serializer_class = LoginSerializer
    permission_classes = [permissions.AllowAny]
    authentication_classes = []


class MeSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    username = serializers.CharField()
    first_name = serializers.CharField()
    last_name = serializers.CharField()
    email = serializers.EmailField()
    rol = serializers.SerializerMethodField()

    def get_rol(self, user):
        return rol_de(user)


class MeView(APIView):
    """GET /api/me/ -> usuario conectado y su rol (cliente o encargado)."""

    def get(self, request):
        return Response(MeSerializer(request.user).data)


class LogoutView(APIView):
    """POST /api/auth/logout/ {refresh} -> invalida el refresh token (lista negra)."""

    def post(self, request):
        try:
            RefreshToken(request.data.get("refresh", "")).blacklist()
        except TokenError:
            return Response({"refresh": ["Token inválido o expirado."]}, status=status.HTTP_400_BAD_REQUEST)
        return Response(status=status.HTTP_205_RESET_CONTENT)
