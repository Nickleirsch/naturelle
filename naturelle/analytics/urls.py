from django.urls import path
from . import views

app_name = 'analytics'

urlpatterns = [
    path('analytics_dashboard/', views.analytics_dashboard, name='analytics_dashboard'),
    path('api/daily-active-users/', views.daily_active_users_data, name='daily_active_users_data'),
    path('api/total-users/', views.total_users_data, name='total_users_data'),
    path('api/carbon-emissions/', views.carbon_emissions_data, name='carbon_emissions_data'),
]
