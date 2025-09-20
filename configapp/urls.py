from django.urls import path
from .views.auth_views import SendEmailOTP, VerifyEmailOTP, RegisterUser

urlpatterns = [
    path("send-otp/", SendEmailOTP.as_view(), name="send-otp"),
    path("verify-otp/", VerifyEmailOTP.as_view(), name="verify-otp"),
    path("register/", RegisterUser.as_view(), name="register"),
]
