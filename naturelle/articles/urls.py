from django.urls import path
from . import views

app_name = 'articles'

urlpatterns = [
    path('manage-articles/', views.manage_articles, name='manage_articles'),
    path('browse-articles/', views.browse_articles, name='browse_articles'),
    path('track_click/<int:article_id>/', views.track_article_click, name='track_click'),
]
