""" Generalized polling generator for async operations """

from __future__ import annotations

import time
from typing import Callable, Optional, TypeVar

try:
    from mureka.shared import MurekaConfig  # type: ignore  # pylint: disable=import-error
except ImportError:
    from ...mureka.shared import MurekaConfig  # type: ignore  # pylint: disable=import-error

try:
    import comfy.utils  # type: ignore  # pylint: disable=import-error
    COMFY = comfy.utils
except ImportError:
    COMFY = None

T = TypeVar('T')


class Generator:
    """ Base class for async operations with polling and progress tracking """

    def __init__(self, timeout_seconds: Optional[float] = None, poll_interval: Optional[float] = None):
        """ Initialize generator with timeout and poll interval """
        self.timeout_seconds = timeout_seconds or MurekaConfig.TIMEOUT_SECONDS
        self.poll_interval = poll_interval or MurekaConfig.POLL_INTERVAL_SECONDS

    def wait_for_completion(self, check_callback: Callable[[], tuple[Optional[T], Optional[int]]]) -> T:
        """ Poll callback until it returns non-None result """
        # Create ComfyUI progress bar
        progress_bar = self._create_progress_bar()

        start_time = time.time()
        progress = 0

        while True:
            if time.time() - start_time > self.timeout_seconds:
                raise RuntimeError(f"Operation timed out after {self.timeout_seconds} seconds")

            callback_result = check_callback()
            if isinstance(callback_result, tuple):
                result, callback_progress = callback_result
            else:
                result, callback_progress = callback_result, None

            if result is not None:
                self._update_progress(100, progress_bar)
                return result

            # Update progress
            if callback_progress is not None:
                progress = callback_progress
            else:
                progress = progress + 10 if progress < 90 else 0

            self._update_progress(progress, progress_bar)
            time.sleep(self.poll_interval)

    def _create_progress_bar(self):
        """ Create ComfyUI progress bar """
        return COMFY.ProgressBar(100)

    def _update_progress(self, progress: int, pbar):
        """ Update progress bar """
        if pbar is not None:
            pbar.update_absolute(progress)


__all__ = [
    "Generator",
]
