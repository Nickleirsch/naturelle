from django.urls import path
from . import views

app_name = 'carbonAPI'

urlpatterns = [
    path('update-api-key/', views.update_api_key, name='update_api_key'),
]
