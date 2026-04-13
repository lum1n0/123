from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from .views import booking_create, index, register


urlpatterns = [
    path("", index, name="index"),
    path("login/", LoginView.as_view(template_name="registration/login.html"), name="login"),
    path("register/", register, name="register"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("book/<int:workplace_id>/", booking_create, name="booking_create"),
]
