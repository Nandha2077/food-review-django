from django import forms
from django.contrib.auth.forms import AuthenticationForm
from .models import CustomUser, PG, Restaurant, Review

# ---------------------------------------------------
# REGISTER FORM (CUSTOM USER) — No validations
# ---------------------------------------------------
class RegisterForm(forms.ModelForm):
    fullname = forms.CharField(max_length=100)
    batch_number = forms.CharField(max_length=20)
    password = forms.CharField(widget=forms.PasswordInput)  # single password field

    class Meta:
        model = CustomUser
        fields = ['username', 'fullname', 'batch_number', 'password']


# ---------------------------------------------------
# LOGIN FORM (optional — if you want custom UI)
# ---------------------------------------------------
class LoginForm(AuthenticationForm):
    username = forms.CharField()
    password = forms.CharField(widget=forms.PasswordInput)


# ---------------------------------------------------
# PG FORM
# ---------------------------------------------------
class PGForm(forms.ModelForm):
    class Meta:
        model = PG
        fields = ['name', 'location', 'price', 'description', 'image']


# ---------------------------------------------------
# RESTAURANT FORM
# ---------------------------------------------------
class RestaurantForm(forms.ModelForm):
    class Meta:
        model = Restaurant
        fields = ['name', 'location', 'description', 'image']


# ---------------------------------------------------
# REVIEW FORM
# ---------------------------------------------------
class ReviewForm(forms.ModelForm):
    rating = forms.IntegerField(min_value=1, max_value=5)

    class Meta:
        model = Review
        fields = ['rating', 'comment']
