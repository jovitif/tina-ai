
import requests

from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


class MetaAPIError(Exception):
    """Erro retornado pela Meta Graph API ou na comunicação com ela."""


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

    def get(
        self,
        endpoint: str,
        params: dict | None = None
    ) -> dict:
        url = f"{self.base_url}/{endpoint.lstrip('/')}"

        try:
            response = self.session.get(
                url,
                params=params,
                timeout=30
            )
        except requests.RequestException as exc:
            raise MetaAPIError(
                f"Falha na comunicação com a Meta API: {exc}"
            ) from exc

        try:
            data = response.json()
        except ValueError as exc:
            raise MetaAPIError(
                "Resposta inválida da Meta API."
            ) from exc

        if not isinstance(data, dict):
            raise MetaAPIError(
                "Formato de resposta inesperado da Meta API."
            )

        if response.status_code >= 400 or "error" in data:
            error = data.get("error") or {}

            if isinstance(error, dict):
                message = error.get(
                    "message",
                    "Erro desconhecido da Meta API."
                )
            else:
                message = "Erro desconhecido da Meta API."

            raise MetaAPIError(message)

        return data
