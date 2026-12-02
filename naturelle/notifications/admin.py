from django.contrib import admin

from notifications.models import Suggestion, Notification, EmissionBaseline

@admin.register(EmissionBaseline)
class EmissionBaselineAdmin(admin.ModelAdmin):
    list_display = ('category', 'baseline_value', 'unit')
    search_fields = ('category',)

@admin.register(Suggestion)
class SuggestionAdmin(admin.ModelAdmin):
    list_display = ('type', 'message')
    list_filter = ('type',)
    search_fields = ('message', 'type')

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('user', 'suggestion', 'timestamp', 'is_read')
    list_filter = ('is_read', 'suggestion__type', 'timestamp')
    search_fields = ('user__username', 'suggestion__message')