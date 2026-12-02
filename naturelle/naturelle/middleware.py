from django.core.exceptions import PermissionDenied
from django.http import HttpResponseForbidden
import logging
import requests
from requests.exceptions import RequestException

#logger = logging.getLogger(__name__)

class AdminIPRestrictionMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response


    # Middleware is disabled when this is not commented out
    def __call__(self, request):
        response = self.get_response(request)
        return response

    # def get_client_ip(self):
    #     try:
    #         response = requests.get('https://api.ipify.org?format=json', timeout=5)
    #         if response.status_code == 200:
    #             return response.json().get('ip')
    #     except RequestException as e:
    #         logger.error(f"Error getting external IP: {e}")
    #     return None

    #     if request.path.startswith('/admin/'):
    #         ip = self.get_client_ip()
    #         if not ip:
    #             x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    #             ip = x_forwarded_for.split(',')[0] if x_forwarded_for else request.META.get('REMOTE_ADDR')
    #
    #         print(f"Admin access attempt from IP: {ip}")
    #         allowed_ips = ['161.142.136.24']
    #         print(f"Allowed IPs: {allowed_ips}")
    #         print(f"Is IP allowed: {ip in allowed_ips}")
    #
    #         # Uncomment to enable IP restriction
    #         #if ip not in allowed_ips:
    #         #     return HttpResponseForbidden(
    #         #        f'Access denied. Your IP ({ip}) is not allowed to access admin.'
    #         #    )
    #
    # response = self.get_response(request)
    # return response