""" Shared download functionality with retry logic """

from __future__ import annotations

import time
from typing import Optional

import requests
from requests.exceptions import RequestException

from .config import MurekaConfig


class MurekaDownloadError(RuntimeError):
    """ Mureka file download failed after all retries """


class DownloadClient:
    """ Client for downloading files with retry logic """

    def download_file_with_retry(self, url: str, timeout_seconds: Optional[int] = None) -> bytes:
        """ Download file to memory with exponential backoff retry logic """
        timeout = timeout_seconds or MurekaConfig.DOWNLOAD_TIMEOUT_SECONDS
        last_exception = None

        for attempt in range(MurekaConfig.MAX_DOWNLOAD_RETRIES):
            try:
                response = requests.get(url, timeout=timeout)
                response.raise_for_status()

                return response.content

            except RequestException as e:
                last_exception = e

                if attempt < MurekaConfig.MAX_DOWNLOAD_RETRIES - 1:
                    # Calculate backoff delay: 1s, 2s, 4s, 8s, 16s
                    delay = MurekaConfig.RETRY_BACKOFF_BASE * (2 ** attempt)
                    time.sleep(delay)

        # All retries failed
        error_msg = f"Failed to download {url} after {MurekaConfig.MAX_DOWNLOAD_RETRIES} attempts. Last error: {last_exception}"
        raise MurekaDownloadError(error_msg)


__all__ = [
    "MurekaDownloadError",
    "DownloadClient",
]
