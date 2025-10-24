""" Mureka instrumental generation client functionality """

from __future__ import annotations

from typing import Optional

from .shared import MurekaClient, GenerationResult


__all__ = [
    "InstrumentalClient",
    "MurekaGenerationFailedError",
    "MurekaGenerationTimeoutError",
    "MurekaGenerationCancelledError",
]


class MurekaGenerationFailedError(RuntimeError):
    """ Mureka generation failed """


class MurekaGenerationTimeoutError(TimeoutError):
    """ Mureka generation timed out """


class MurekaGenerationCancelledError(RuntimeError):
    """ Mureka generation cancelled """


class InstrumentalClient(MurekaClient):
    """ Class client for Mureka instrumental generation """

    GENERATE_PATH: str = "/v1/instrumental/generate"
    QUERY_PATH_TEMPLATE: str = "/v1/instrumental/query/{task_id}"

    def generate_instrumental(self, prompt: str, model: str) -> str:
        """ Generate instrumental and return task_id (non-blocking) """
        payload = {"prompt": prompt, "model": model, "n": 1}
        data = self.make_request(self.GENERATE_PATH, "POST", payload)
        task_id = data.get("id")
        if not task_id:
            raise RuntimeError("Mureka generate response missing id")
        return task_id

    def check_task_status(self, task_id: str) -> Optional[GenerationResult]:
        """ Check task status and return GenerationResult if complete, None if still processing """
        path = self.QUERY_PATH_TEMPLATE.format(task_id=task_id)
        data = self.make_request(path)

        status = str(data.get("status", "")).lower()
        if status == "succeeded":
            return GenerationResult(**data)

        if status == "failed":
            raise MurekaGenerationFailedError(f"Mureka generation failed for task {task_id}")

        if status == "timeouted":
            raise MurekaGenerationTimeoutError(f"Mureka generation timed out for task {task_id}")

        if status == "cancelled":
            raise MurekaGenerationCancelledError(f"Mureka generation cancelled for task {task_id}")

        return None
