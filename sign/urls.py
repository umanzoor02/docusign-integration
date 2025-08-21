from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('register/', views.register, name='register'),
    path('home',views.home,name='home'),
    # Document upload & list
    path('upload/', views.upload_document, name='upload'),
    path('', views.all_document, name='all_document'),
    
    path('login/', auth_views.LoginView.as_view(template_name='sign/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),

    # Docusign workflow
    path("docusign/start/<int:document_id>/", views.start_signing, name="start_signing"),  
    path("docusign/return/", views.signing_return, name="signing_return"),
    path("docusign/download/<str:envelope_id>/", views.download_signed, name="download_signed"),

]
