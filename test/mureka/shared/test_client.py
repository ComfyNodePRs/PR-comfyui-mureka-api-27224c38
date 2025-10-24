""" Tests for MurekaClient base class """

import unittest
from unittest.mock import Mock, patch

import requests

from src.mureka.shared.client import MurekaClient  # type: ignore  # pylint: disable=import-error


class TestMurekaClient(unittest.TestCase):
    """ Test base MurekaClient functionality """

    def setUp(self) -> None:
        """ Set up test client """
        self.api_key = "test_api_key"
        self.client = MurekaClient(api_key=self.api_key)

    def test_init(self) -> None:
        """ Test client initialization """
        self.assertEqual(self.client._api_key, self.api_key)
        self.assertEqual(self.client._base_url, "https://api.mureka.ai")

    def test_headers(self) -> None:
        """ Test header generation """
        headers = self.client._headers()
        expected = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        self.assertEqual(headers, expected)

    @patch("src.mureka.shared.client.requests.get")
    def test_make_request_get_success(self, mock_get: Mock) -> None:
        """ Test successful GET request """
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.text = '{"test": "data"}'
        mock_response.json.return_value = {"test": "data"}
        mock_get.return_value = mock_response

        result = self.client.make_request("/test/path")

        self.assertEqual(result, {"test": "data"})
        mock_get.assert_called_once()

    @patch("src.mureka.shared.client.requests.post")
    def test_make_request_post_success(self, mock_post: Mock) -> None:
        """ Test successful POST request """
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.text = '{"result": "success"}'
        mock_response.json.return_value = {"result": "success"}
        mock_post.return_value = mock_response

        payload = {"key": "value"}
        result = self.client.make_request("/test/path", "POST", payload)

        self.assertEqual(result, {"result": "success"})
        mock_post.assert_called_once()

    @patch("src.mureka.shared.client.requests.get")
    def test_make_request_client_error(self, mock_get: Mock) -> None:
        """ Test client error (400-499) handling """
        mock_response = Mock()
        mock_response.status_code = 400
        mock_response.text = '{"error": {"message": "Bad Request"}}'
        mock_response.json.return_value = {"error": {"message": "Bad Request"}}
        mock_get.return_value = mock_response

        with self.assertRaises(RuntimeError) as context:
            self.client.make_request("/test/path")

        error_msg = str(context.exception)
        self.assertIn("Bad Request", error_msg)
        self.assertIn("Status Response: 400", error_msg)

    @patch("src.mureka.shared.client.requests.get")
    def test_make_request_server_error(self, mock_get: Mock) -> None:
        """ Test server error (500+) handling """
        mock_response = Mock()
        mock_response.status_code = 500
        mock_response.text = "Internal Server Error"
        mock_response.json.side_effect = ValueError("Invalid JSON")
        mock_get.return_value = mock_response

        with self.assertRaises(RuntimeError) as context:
            self.client.make_request("/test/path")

        error_msg = str(context.exception)
        self.assertIn("Mureka request failed: HTTP 500", error_msg)
        self.assertIn("Internal Server Error", error_msg)

    @patch("src.mureka.shared.client.requests.get")
    def test_make_request_structured_error_with_trace(self, mock_get: Mock) -> None:
        """ Test structured error formatting with trace_id """
        mock_response = Mock()
        mock_response.status_code = 429
        mock_response.text = '{"error": {"message": "You exceeded your current quota"}, "trace_id": "dfcf2f6184526d41af0090a206ef068d"}'
        mock_response.json.return_value = {
            "error": {"message": "You exceeded your current quota"},
            "trace_id": "dfcf2f6184526d41af0090a206ef068d"
        }
        mock_get.return_value = mock_response

        with self.assertRaises(RuntimeError) as context:
            self.client.make_request("/test/path")

        error_msg = str(context.exception)
        self.assertIn("You exceeded your current quota", error_msg)
        self.assertIn("Status Response: 429", error_msg)
        self.assertIn("Trace: dfcf2f6184526d41af0090a206ef068d", error_msg)

    @patch("src.mureka.shared.client.requests.get")
    def test_make_request_error_fallback_format(self, mock_get: Mock) -> None:
        """ Test error formatting fallback when JSON parsing fails """
        mock_response = Mock()
        mock_response.status_code = 404
        mock_response.text = "Not Found"
        mock_response.json.side_effect = ValueError("Invalid JSON")
        mock_get.return_value = mock_response

        with self.assertRaises(RuntimeError) as context:
            self.client.make_request("/test/path")

        error_msg = str(context.exception)
        self.assertIn("Mureka request failed: HTTP 404", error_msg)
        self.assertIn("Not Found", error_msg)

    @patch("src.mureka.shared.client.requests.get")
    def test_make_request_empty_response(self, mock_get: Mock) -> None:
        """ Test empty response handling """
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.text = ""
        mock_get.return_value = mock_response

        with self.assertRaises(RuntimeError) as context:
            self.client.make_request("/test/path")

        self.assertIn("Mureka API returned empty response", str(context.exception))

    @patch("src.mureka.shared.client.requests.get")
    def test_make_request_invalid_json(self, mock_get: Mock) -> None:
        """ Test invalid JSON response handling """
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.text = "invalid json"
        mock_response.json.side_effect = ValueError("Invalid JSON")
        mock_get.return_value = mock_response

        with self.assertRaises(RuntimeError) as context:
            self.client.make_request("/test/path")

        self.assertIn("Invalid JSON response from Mureka API", str(context.exception))

    def test_make_request_unsupported_method(self) -> None:
        """ Test unsupported HTTP method """
        with self.assertRaises(ValueError) as context:
            self.client.make_request("/test/path", "PUT")

        self.assertIn("Unsupported HTTP method: PUT", str(context.exception))

    @patch("src.mureka.shared.client.requests.get")
    def test_make_request_additional_headers(self, mock_get: Mock) -> None:
        """ Test request with additional headers """
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.text = '{"test": "data"}'
        mock_response.json.return_value = {"test": "data"}
        mock_get.return_value = mock_response

        additional_headers = {"X-Custom": "value"}
        self.client.make_request("/test/path", additional_headers=additional_headers)

        # Check that the call was made with merged headers
        call_args = mock_get.call_args
        headers = call_args[1]["headers"]
        self.assertIn("Authorization", headers)
        self.assertIn("Content-Type", headers)
        self.assertEqual(headers["X-Custom"], "value")

    @patch("src.mureka.shared.client.requests.get")
    def test_make_request_network_error(self, mock_get: Mock) -> None:
        """ Test network error handling """
        mock_get.side_effect = requests.ConnectionError("Network error")

        with self.assertRaises(requests.ConnectionError):
            self.client.make_request("/test/path")

    @patch("src.mureka.shared.client.requests.get")
    def test_make_request_timeout_error(self, mock_get: Mock) -> None:
        """ Test timeout error handling """
        mock_get.side_effect = requests.Timeout("Request timeout")

        with self.assertRaises(requests.Timeout):
            self.client.make_request("/test/path")


if __name__ == "__main__":
    unittest.main()
