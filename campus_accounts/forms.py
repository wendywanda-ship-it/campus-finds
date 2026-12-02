from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model
from django.db import transaction

from .models import StudentProfile

User = get_user_model()


class RegistrationForm(UserCreationForm):
    full_name = forms.CharField(max_length=150)
    email = forms.EmailField(required=True)
    student_registration_number = forms.CharField(max_length=40)
    department = forms.CharField(max_length=120)

    class Meta:
        model = User
        fields = (
            'full_name',
            'username',
            'email',
            'student_registration_number',
            'department',
            'password1',
            'password2',
        )

    def clean_username(self):
        username = self.cleaned_data['username'].strip()
        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError('This username is already in use.')
        return username

    def clean_email(self):
        email = self.cleaned_data['email'].strip()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('An account with this email already exists.')
        return email

    def clean_student_registration_number(self):
        number = self.cleaned_data['student_registration_number'].strip()
        if StudentProfile.objects.filter(
            student_registration_number__iexact=number
        ).exists():
            raise forms.ValidationError(
                'This student registration number is already registered.'
            )
        return number

    @transaction.atomic
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['full_name'].strip()
        if commit:
            user.save()
            StudentProfile.objects.create(
                user=user,
                student_registration_number=self.cleaned_data[
                    'student_registration_number'
                ],
                department=self.cleaned_data['department'].strip(),
            )
        return user