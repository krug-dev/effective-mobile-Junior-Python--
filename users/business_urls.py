from django.urls import path
from . import business_views

urlpatterns = [
    path('objects/', business_views.business_objects_list, name='business_objects_list'),
    path('objects/<int:pk>/', business_views.business_object_detail, name='business_object_detail'),
    path('my/', business_views.my_objects, name='my_objects'),
    path('public/', business_views.public_info, name='public_info'),
]