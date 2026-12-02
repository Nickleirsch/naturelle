from django.urls import path
from . import views

app_name = 'pet'

urlpatterns = [
    path('', views.view_pet, name='view_pet'),
    path('rename/', views.rename_pet, name='rename_pet'),
]
