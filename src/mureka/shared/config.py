""" Configuration constants for Mureka API client """

from dataclasses import dataclass


@dataclass(frozen=True)
class MurekaConfig:
    """ Configuration constants for Mureka API operations """

    # Polling configuration
    POLL_INTERVAL_SECONDS: float = 2.0  # pylint: disable=invalid-name
    TIMEOUT_SECONDS: float = 600.0  # pylint: disable=invalid-name

    # HTTP timeouts
    REQUEST_TIMEOUT_SECONDS: int = 30  # pylint: disable=invalid-name
    DOWNLOAD_TIMEOUT_SECONDS: int = 60  # pylint: disable=invalid-name

    # Download retry configuration
    MAX_DOWNLOAD_RETRIES: int = 5  # pylint: disable=invalid-name
    RETRY_BACKOFF_BASE: float = 1.0  # pylint: disable=invalid-name


__all__ = [
    "MurekaConfig",
]
