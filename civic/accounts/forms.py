from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from config.forms import BootstrapMixin
from .models import User

class RegisterForm(BootstrapMixin, UserCreationForm):
    email = forms.EmailField()

    class Meta:
        model = User
        fields = ["username", "first_name", "last_name", "email", "phone"]

class LoginForm(BootstrapMixin, AuthenticationForm):
    pass

class ProfileForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = User
        fields = ["first_name", "last_name", "email", "phone"]
