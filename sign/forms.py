from django import forms 
from django.contrib.auth.forms import UserCreationForm
from . models import CustomUser,Document
class CustomUserForm(UserCreationForm):
    class Meta:
        model=CustomUser
        fields=['username','email','role','password1','password2']
        
        def clean_email(self):
            email=self.cleaned_date.get('email')
            if not email:
                raise forms.ValidationError("Email not provided!")
            if CustomUser.objects.filter(email=email).exists():
                raise forms.ValidationError("User with this email already exsts!")
            return email              
        
        
class DocumentForm(forms.ModelForm):
    class Meta:
        model=Document
        fields=['file','assign_to','sign_at']