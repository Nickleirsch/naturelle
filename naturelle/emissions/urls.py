from django.urls import path
from . import views
# from .views import EmissionsDashboardView, EmissionsDataAPIView

app_name = 'emissions'

urlpatterns = [
    path("log-emission/", views.log_emission, name="log_emission"),
    path("monitor-emission/", views.monitor_emission, name="monitor_emission"),
    path('delete_entry/<int:entry_id>/', views.delete_entry, name='delete_entry'),
    # path('dashboard/', EmissionsDashboardView.as_view(), name='dashboard'),
    # path('api/data/', EmissionsDataAPIView.as_view(), name='api_data'),
]
