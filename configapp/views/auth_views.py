import random
from django.core.cache import cache
from django.core.mail import send_mail
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from ..serializers.user_serializers import (
    SendOTPSerializer, VerifyEmailSerializer, RegisterSerializer, UserSerializer
)


def generate_otp():
    return str(random.randint(1000, 9999))


class SendEmailOTP(APIView):
    permission_classes = [permissions.AllowAny]

    @swagger_auto_schema(request_body=SendOTPSerializer,
                         responses={200: "OTP sent", 400: "Bad request"})
    def post(self, request):
        serializer = SendOTPSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data["email"]
        otp = generate_otp()
        cache.set(email, otp, 600)  # 10 daqiqa

        # send_mail ishlashi uchun settings.py to'g'ri bo'lishi kerak
        send_mail(
            subject="Your OTP code",
            message=f"Your OTP code is: {otp}",
            from_email=None,  # agar settings.EMAIL_HOST_USER mavjud bo'lsa None ishlaydi
            recipient_list=[email],
            fail_silently=False,
        )

        return Response({"detail": "OTP sent to email"}, status=status.HTTP_200_OK)


class VerifyEmailOTP(APIView):
    permission_classes = [permissions.AllowAny]

    @swagger_auto_schema(request_body=VerifyEmailSerializer,
                         responses={200: "OTP OK", 400: "Invalid/Expired"})
    def post(self, request):
        serializer = VerifyEmailSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data["email"]
        otp = serializer.validated_data["otp"]

        cached = cache.get(email)
        if cached and str(cached) == str(otp):
            return Response({"detail": "OTP verified"}, status=status.HTTP_200_OK)
        return Response({"detail": "Invalid or expired OTP"}, status=status.HTTP_400_BAD_REQUEST)


class RegisterUser(APIView):
    permission_classes = [permissions.AllowAny]

    @swagger_auto_schema(request_body=RegisterSerializer, responses={201: UserSerializer})
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data.get("email")
        cached = cache.get(email)
        if not cached:
            return Response({"detail": "OTP not verified or expired. Please request OTP."},
                            status=status.HTTP_400_BAD_REQUEST)

        user = serializer.save()
        # agar xohlasangiz cache-dan oʻchirib tashlang
        cache.delete(email)
        return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)
