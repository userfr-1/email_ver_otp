import random
from django.core.cache import cache
from django.core.mail import send_mail
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import status, permissions
from drf_yasg.utils import swagger_auto_schema

from ..models.auth_user import User
from ..serializers.user_serializers import UserSerializer, RegisterSerializer, VerifyEmailSerializer


def generate_otp():
    """4 xonali OTP yaratish"""
    return str(random.randint(1000, 9999))


class SendEmailOTP(APIView):
    permission_classes = [permissions.AllowAny]

    @swagger_auto_schema(request_body=VerifyEmailSerializer)
    def post(self, request):
        email = request.data.get("email")
        if not email:
            return Response({"detail": "Email required"}, status=status.HTTP_400_BAD_REQUEST)

        otp = generate_otp()
        cache.set(email, otp, 600)  # 10 minutga cache

        send_mail(
            "Your OTP Code",
            f"Your OTP is {otp}. It will expire in 10 minutes.",
            "noreply@example.com",
            [email],
            fail_silently=False,
        )

        return Response({"detail": "OTP sent to email"}, status=status.HTTP_200_OK)


class VerifyEmailOTP(APIView):
    permission_classes = [permissions.AllowAny]

    @swagger_auto_schema(request_body=VerifyEmailSerializer)
    def post(self, request):
        email = request.data.get("email")
        otp = request.data.get("otp")

        cached_otp = cache.get(email)
        if not cached_otp:
            return Response({"detail": "OTP expired"}, status=status.HTTP_400_BAD_REQUEST)

        if str(otp) == str(cached_otp):
            return Response({"detail": "OTP verified"}, status=status.HTTP_200_OK)
        return Response({"detail": "Invalid OTP"}, status=status.HTTP_400_BAD_REQUEST)


class RegisterUser(APIView):
    permission_classes = [permissions.AllowAny]

    @swagger_auto_schema(request_body=RegisterSerializer)
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            email = serializer.validated_data.get("email")

            # OTPni tekshirish
            cached_otp = cache.get(email)
            if not cached_otp:
                return Response({"detail": "OTP required before registration"}, status=status.HTTP_400_BAD_REQUEST)

            # Userni yaratish
            serializer.save()
            return Response({"detail": "User created"}, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
