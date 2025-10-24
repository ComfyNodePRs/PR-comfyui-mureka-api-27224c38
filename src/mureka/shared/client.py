""" Base client for Mureka API operations """

from typing import Any, Dict, Optional

import requests

try:
    from mureka.shared import MurekaConfig  # type: ignore  # pylint: disable=import-error
except ImportError:
    from .config import MurekaConfig  # type: ignore  # pylint: disable=import-error


__all__ = [
    "MurekaClient",
]


class MurekaClient:
    """ Base client class for Mureka API operations """

    # API base URL
    BASE_URL: str = "https://api.mureka.ai"

    def __init__(self, api_key: str) -> None:
        self._api_key: str = api_key
        self._base_url: str = self.BASE_URL

    def make_request(self, path: str, method: str = "GET", json_data: Optional[Dict[str, Any]] = None,
                     additional_headers: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
        """ Make HTTP request with common error handling and JSON parsing """
        url = f"{self._base_url}{path}"
        headers = self._headers()

        if additional_headers:
            headers.update(additional_headers)

        if method.upper() == "GET":
            response = requests.get(url, headers=headers, timeout=MurekaConfig.REQUEST_TIMEOUT_SECONDS)
        elif method.upper() == "POST":
            response = requests.post(url, json=json_data, headers=headers, timeout=MurekaConfig.REQUEST_TIMEOUT_SECONDS)
        else:
            raise ValueError(f"Unsupported HTTP method: {method}")

        if response.status_code >= 400:
            error_message = self._format_error_response(response)
            raise RuntimeError(error_message)

        if not response.text.strip():
            raise RuntimeError(f"Mureka API returned empty response. Status: {response.status_code}, URL: {url}")

        try:
            response_json = response.json()
            return response_json
        except ValueError as e:
            error_msg = f"Invalid JSON response from Mureka API: {e}"
            error_msg += f"\nStatus Code: {response.status_code}"
            error_msg += f"\nURL: {url}"
            response_text = getattr(response, 'text', 'No response text available')
            if isinstance(response_text, str) and len(response_text) > 200:
                response_text = response_text[:200] + "..."
            error_msg += f"\nResponse Content: {response_text}"
            raise RuntimeError(error_msg) from e

    def _format_error_response(self, response: requests.Response) -> str:
        """ Format error response into readable structure """
        try:
            error_data = response.json()

            # Extract error message and trace_id if available
            error_message = None
            trace_id = None

            if isinstance(error_data, dict):
                if "error" in error_data and isinstance(error_data["error"], dict):
                    error_message = error_data["error"].get("message")
                trace_id = error_data.get("trace_id")

            # If we have the expected fields, format nicely
            if error_message and trace_id:
                return f"{error_message}\n\nStatus Response: {response.status_code} Trace: {trace_id}"
            if error_message:
                return f"{error_message}\n\nStatus Response: {response.status_code}"

        except (ValueError, TypeError):
            # JSON parsing failed or unexpected structure
            pass

        # Fallback to displaying full response
        return f"Mureka request failed: HTTP {response.status_code} {response.text}"

    def _headers(self) -> Dict[str, str]:
        """ Get authorization headers """
        return {"Authorization": f"Bearer {self._api_key}", "Content-Type": "application/json"}
