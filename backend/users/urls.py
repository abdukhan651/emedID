from django.urls import path
from . import views

app_name = 'users'

urlpatterns = [
    path('register/', views.UserRegistrationView.as_view(), name='register'),
    path('profile/', views.UserProfileView.as_view(), name='profile'),
    path('fayda-login/', views.fayda_login, name='fayda_login'),
    path('fayda-authorize/', views.fayda_authorize, name='fayda_authorize'),
    path('fayda-callback/', views.fayda_callback, name='fayda_callback'),
] 