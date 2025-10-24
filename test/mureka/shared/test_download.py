""" Tests for Mureka shared download functionality """

from unittest.mock import Mock, patch

import pytest
from requests.exceptions import RequestException, Timeout, ConnectionError as RequestsConnectionError

from mureka.shared.download import MurekaDownloadError, DownloadClient
from mureka.shared.config import MurekaConfig


class TestDownloadClient:
    """ Test cases for DownloadClient class """

    def test_download_success_first_attempt(self):
        """ Test successful download on first attempt """
        mock_response = Mock()
        mock_response.content = b"test audio content"
        mock_response.raise_for_status.return_value = None

        with patch('mureka.shared.download.requests.get', return_value=mock_response) as mock_get:
            client = DownloadClient()
            result = client.download_file_with_retry("https://example.com/test.mp3")

            assert result == b"test audio content"
            mock_get.assert_called_once_with("https://example.com/test.mp3", timeout=MurekaConfig.DOWNLOAD_TIMEOUT_SECONDS)

    def test_download_success_with_custom_timeout(self):
        """ Test successful download with custom timeout """
        mock_response = Mock()
        mock_response.content = b"test audio content"
        mock_response.raise_for_status.return_value = None

        with patch('mureka.shared.download.requests.get', return_value=mock_response) as mock_get:
            client = DownloadClient()
            result = client.download_file_with_retry("https://example.com/test.mp3", timeout_seconds=120)

            assert result == b"test audio content"
            mock_get.assert_called_once_with("https://example.com/test.mp3", timeout=120)

    def test_download_success_after_retries(self):
        """ Test successful download after some retries """
        mock_response = Mock()
        mock_response.content = b"success after retries"
        mock_response.raise_for_status.return_value = None

        # First 2 calls fail, third succeeds
        with patch('mureka.shared.download.requests.get', side_effect=[
            RequestException("Network error"),
            RequestException("Network error"),
            mock_response
        ]) as mock_get:
            with patch('mureka.shared.download.time.sleep') as mock_sleep:
                client = DownloadClient()
                result = client.download_file_with_retry("https://example.com/test.mp3")

                assert result == b"success after retries"
                assert mock_get.call_count == 3
                assert mock_sleep.call_count == 2  # Should sleep 2 times (after first 2 failures)

                # Check sleep delays: 1s, 2s
                expected_delays = [1.0, 2.0]
                actual_delays = [call[0][0] for call in mock_sleep.call_args_list]
                assert actual_delays == expected_delays

    def test_download_failure_all_retries_exhausted(self):
        """ Test download failure after all retries are exhausted """
        with patch('mureka.shared.download.requests.get', side_effect=RequestException("Network error")) as mock_get:
            with patch('mureka.shared.download.time.sleep') as mock_sleep:
                with pytest.raises(MurekaDownloadError, match="Failed to download.*after 5 attempts"):
                    client = DownloadClient()
                    client.download_file_with_retry("https://example.com/test.mp3")

                assert mock_get.call_count == MurekaConfig.MAX_DOWNLOAD_RETRIES
                assert mock_sleep.call_count == MurekaConfig.MAX_DOWNLOAD_RETRIES - 1

                # Check exponential backoff delays: 1s, 2s, 4s, 8s
                expected_delays = [1.0, 2.0, 4.0, 8.0]
                actual_delays = [call[0][0] for call in mock_sleep.call_args_list]
                assert actual_delays == expected_delays

    def test_download_failure_different_exception_types(self):
        """ Test download failure with different types of exceptions """
        test_cases = [
            (RequestsConnectionError("Connection failed"), "Connection failed"),
            (Timeout("Request timed out"), "Request timed out"),
            (RequestException("Generic request error"), "Generic request error"),
        ]

        for exception, expected_message in test_cases:
            with patch('mureka.shared.download.requests.get', side_effect=exception):
                with patch('mureka.shared.download.time.sleep') as _mock_sleep:
                    with pytest.raises(MurekaDownloadError, match=f"Failed to download.*Last error: {expected_message}"):
                        client = DownloadClient()
                        client.download_file_with_retry("https://example.com/test.mp3")

    def test_download_failure_http_error(self):
        """ Test download failure with HTTP error status """
        mock_response = Mock()
        mock_response.raise_for_status.side_effect = RequestException("404 Client Error: Not Found")

        with patch('mureka.shared.download.requests.get', return_value=mock_response):
            with patch('mureka.shared.download.time.sleep') as _mock_sleep:
                with pytest.raises(MurekaDownloadError, match="Failed to download.*404 Client Error"):
                    client = DownloadClient()
                    client.download_file_with_retry("https://example.com/nonexistent.mp3")

    def test_download_retry_backoff_calculation(self):
        """ Test that retry backoff delays are calculated correctly """
        with patch('mureka.shared.download.requests.get', side_effect=RequestException("Network error")):
            with patch('mureka.shared.download.time.sleep') as mock_sleep:
                with pytest.raises(MurekaDownloadError):
                    client = DownloadClient()
                    client.download_file_with_retry("https://example.com/test.mp3")

                # Verify exponential backoff: base * (2 ** attempt)
                expected_delays = [
                    MurekaConfig.RETRY_BACKOFF_BASE * (2 ** 0),  # 1.0
                    MurekaConfig.RETRY_BACKOFF_BASE * (2 ** 1),  # 2.0
                    MurekaConfig.RETRY_BACKOFF_BASE * (2 ** 2),  # 4.0
                    MurekaConfig.RETRY_BACKOFF_BASE * (2 ** 3),  # 8.0
                ]

                actual_delays = [call[0][0] for call in mock_sleep.call_args_list]
                assert actual_delays == expected_delays

    def test_download_uses_config_constants(self):
        """ Test that download function uses MurekaConfig constants """
        mock_response = Mock()
        mock_response.content = b"test content"
        mock_response.raise_for_status.return_value = None

        with patch('mureka.shared.download.requests.get', return_value=mock_response) as mock_get:
            client = DownloadClient()
            client.download_file_with_retry("https://example.com/test.mp3")

            # Verify timeout uses config constant
            mock_get.assert_called_once_with("https://example.com/test.mp3", timeout=MurekaConfig.DOWNLOAD_TIMEOUT_SECONDS)

    def test_download_empty_content(self):
        """ Test download with empty content """
        mock_response = Mock()
        mock_response.content = b""
        mock_response.raise_for_status.return_value = None

        with patch('mureka.shared.download.requests.get', return_value=mock_response):
            client = DownloadClient()
            result = client.download_file_with_retry("https://example.com/empty.mp3")

            assert result == b""

    def test_download_large_content(self):
        """ Test download with large content """
        large_content = b"x" * (1024 * 1024)  # 1MB of data

        mock_response = Mock()
        mock_response.content = large_content
        mock_response.raise_for_status.return_value = None

        with patch('mureka.shared.download.requests.get', return_value=mock_response):
            client = DownloadClient()
            result = client.download_file_with_retry("https://example.com/large.mp3")

            assert result == large_content
            assert len(result) == 1024 * 1024


class TestMurekaDownloadError:
    """ Test cases for MurekaDownloadError exception """

    def test_exception_inheritance(self):
        """ Test that MurekaDownloadError inherits from RuntimeError """
        error = MurekaDownloadError("Test error message")
        assert isinstance(error, RuntimeError)
        assert str(error) == "Test error message"

    def test_exception_with_custom_message(self):
        """ Test exception with custom error message """
        custom_message = "Custom download failed message"
        error = MurekaDownloadError(custom_message)
        assert str(error) == custom_message
