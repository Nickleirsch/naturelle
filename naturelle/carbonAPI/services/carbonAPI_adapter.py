import pycurl
import json
from io import BytesIO
from typing import Tuple
from carbonAPI.models import APIResponse, APIRequest, CarbonAPI
from emissions.services.emission_base import EmissionSource

class CarbonAPIAdapter:
    # Adapter class to handle interaction between the internal emission calculation system
    # and the external Climatiq API service.
    # This class follows the Adapter design pattern to convert internal emission source
    # representations into API requests and transform API responses back into a usable format

    def __init__(self, carbon_api: CarbonAPI):
        self.carbon_api = carbon_api

    # Main function to calculate emissions based on an emission source.
    def calculate_emission(self, emission_source: EmissionSource) -> Tuple[float, str]:
        request = self.convert_to_api_request(emission_source)
        response = self._make_api_call(request)
        return self.convert_from_api_response(response)

    # Converts the internal emission source representation into an API request format by calling the
    # 'makeParameters' method of an emission source.
    def convert_to_api_request(self, emission_source: EmissionSource) -> APIRequest:
        return APIRequest.objects.create(
            request_type="emission_calculation",
            parameters=emission_source.makeParameters()
        )

    # Converts the API response into a format usable by the internal system (unit is kg C02e).
    def convert_from_api_response(self, response: APIResponse) -> Tuple[float, str]:
        return response.co2_emission, response.co2e_unit

    # Makes the actual API call to the Climatiq service using pycurl.
    def _make_api_call(self, request: APIRequest) -> APIResponse:
        buffer = BytesIO()
        curl = pycurl.Curl()

        curl.setopt(curl.URL, 'https://api.climatiq.io/data/v1/estimate')
        headers = [
            f'Authorization: Bearer {self.carbon_api.api_key}',
            'Content-Type: application/json',
            'User-Agent: Mozilla/5.0'
        ]
        curl.setopt(curl.HTTPHEADER, headers)
        curl.setopt(curl.POSTFIELDS, json.dumps(request.parameters))
        curl.setopt(curl.WRITEDATA, buffer)

        try:
            curl.perform()
            status_code = curl.getinfo(pycurl.HTTP_CODE)
            response_data = buffer.getvalue().decode('utf-8')

            if status_code == 200:
                parsed = json.loads(response_data)
                return APIResponse.objects.create(
                    request=request,
                    co2_emission=parsed.get('co2e', 0.0),
                    co2e_unit=parsed.get('co2e_unit', 'kg')
                )
            else:
                raise Exception(f"API request failed with status {status_code}: {response_data}")
        finally:
            curl.close()