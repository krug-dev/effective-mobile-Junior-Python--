from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register, name='register'),
    path('login/', views.login, name='login'),
    path('logout/', views.logout, name='logout'),
    path('profile/', views.profile, name='profile'),
    path('delete/', views.delete_account, name='delete_account'),
    path('refresh/', views.refresh_token, name='refresh_token'),
    path('rules/', views.access_rules, name='access_rules'),
    path('roles/', views.roles, name='roles'),
    path('elements/', views.business_elements, name='business_elements'),
]