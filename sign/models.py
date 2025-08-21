from django.db import models
from django.contrib.auth import get_user_model
from django.contrib.auth.models import AbstractUser


class Role(models.TextChoices):
    Hr='Hr','Human Resource'
    CEO='CEO',"Cheif Executive Officer"
    CTO="CTO",'Cheif Technology Officer'
    EMP="EMP","Employee"
class CustomUser(AbstractUser):
    email=models.EmailField(unique=True,null=True,blank=True) 
    role=models.CharField(choices=Role.choices,max_length=10)   
    
    USERNAME_FIELD='email'
    REQUIRED_FIELDS=['username']
    
    def __str__(self):
        return self.username

User=get_user_model() 
    
class Document(models.Model):
    uploaded_by =models.ForeignKey(User, on_delete=models.CASCADE, related_name='uploaded_documents')
    uploaded_at=models.DateTimeField(auto_now_add=True)
    file=models.FileField(
        upload_to='unsigned_docs/',
        null=True,
        blank=True,
        max_length=255,
        )
    is_signed=models.BooleanField(default=False)
    assign_to=models.ForeignKey(User, on_delete=models.CASCADE, related_name='assigned_documents')
    envelope_id = models.CharField(max_length=255, blank=True, null=True)
    signed_file = models.FileField(upload_to="signed_docs/", blank=True, null=True)
    sign_at = models.CharField(max_length=100, help_text="Anchor text inside PDF where signature should appear",blank=True,null=True)

    
    def __str__(self):
        return f"Document uploaded by {self.uploaded_by} at {self.uploaded_at}"