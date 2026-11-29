
# app/integrations/meta_client.py

import requests

from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


class MetaAPIError(Exception):
    """Erro retornado pela Meta Graph API."""


class MetaClient:
    BASE_URL = "https://graph.facebook.com"

    def __init__(self, access_token: str, api_version: str):
        self.base_url = f"{self.BASE_URL}/{api_version}"

        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {access_token}"
        })

        retry = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["GET"]
        )

        adapter = HTTPAdapter(max_retries=retry)
        self.session.mount("https://", adapter)

    def get(self, endpoint: str, params: dict | None = None):
        url = f"{self.base_url}/{endpoint.lstrip('/')}"

        response = self.session.get(
            url,
            params=params,
            timeout=30
        )

        try:
            data = response.json()
        except ValueError:
            response.raise_for_status()
            raise MetaAPIError("Resposta inválida da Meta API.")

        if response.status_code >= 400 or "error" in data:
            error = data.get("error", {})
            message = error.get("message", "Erro desconhecido")
            raise MetaAPIError(message)

        return data
