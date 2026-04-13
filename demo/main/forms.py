from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User


class BookingCreateForm(forms.Form):
    booking_date = forms.DateField(widget=forms.DateInput(attrs={"type": "date"}))
    booking_time = forms.TimeField(widget=forms.TimeInput(attrs={"type": "time"}))
    activity_start = forms.TimeField(widget=forms.TimeInput(attrs={"type": "time"}))


class RegisterForm(UserCreationForm):
    class Meta:
        model = User
        fields = ("username", "password1", "password2")
