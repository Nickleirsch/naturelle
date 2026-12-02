from django.contrib import admin
from .models import Pet

@admin.register(Pet)
class PetAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'level', 'emotion', 'get_mood', 'last_interaction')
    list_filter = ('level', 'last_interaction')
    search_fields = ('name', 'user__username')
    readonly_fields = ('get_mood',)

