from django.urls import path
from . import views

app_name = 'notifications'

urlpatterns = [
    path('', views.view_notifications, name='view_notifications'),
    path('<int:notification_id>/mark-read/', views.mark_notification_as_read, name='mark_notification_as_read'),
    path('<int:notification_id>/delete/', views.delete_notification, name='delete_notification'),
    path('trigger-daily/', views.trigger_daily_suggestions, name='trigger_daily_suggestions'),
]
