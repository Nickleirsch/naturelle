from django.contrib import admin

from carbonAPI.models import CarbonAPI, APIRequest, APIResponse

# Register your models here.
admin.site.register(CarbonAPI)
admin.site.register(APIRequest)
admin.site.register(APIResponse)