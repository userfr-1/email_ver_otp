from rest_framework import serializers
from ..models.auth_user import User

class SendOTPSerializer(serializers.Serializer):
    email = serializers.EmailField()


class VerifyEmailSerializer(serializers.Serializer):
    email = serializers.EmailField()
    otp = serializers.CharField(max_length=6)  # biz 4 ham ishlatsa boladi, lekin 6 umumiy


class RegisterSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["email", "phone_number", "password"]

    def create(self, validated_data):

        user = User.objects.create_user(
            email=validated_data.get("email"),
            password=validated_data.get("password"),
            phone_number=validated_data.get("phone_number"),
        )
        return user


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "email", "phone_number", "is_active", "is_teacher", "is_student"]
