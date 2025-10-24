""" Mureka song generation client functionality """

from __future__ import annotations

from typing import Optional

from .shared import MurekaClient, GenerationResult


__all__ = [
    "SongClient",
    "MurekaSongGenerationFailedError",
    "MurekaSongGenerationTimeoutError",
    "MurekaSongGenerationCancelledError",
]


class MurekaSongGenerationFailedError(RuntimeError):
    """ Mureka song generation failed """


class MurekaSongGenerationTimeoutError(TimeoutError):
    """ Mureka song generation timed out """


class MurekaSongGenerationCancelledError(RuntimeError):
    """ Mureka song generation cancelled """


class SongClient(MurekaClient):
    """ Class client for Mureka song generation """

    GENERATE_PATH: str = "/v1/song/generate"
    QUERY_PATH_TEMPLATE: str = "/v1/song/query/{task_id}"

    def generate_song(self, prompt: str, lyrics: str, model: str) -> str:
        """ Generate song and return task_id (non-blocking) """
        payload = {"prompt": prompt, "lyrics": lyrics, "model": model, "n": 1}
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
            raise MurekaSongGenerationFailedError(f"Mureka song generation failed for task {task_id}")

        if status == "timeouted":
            raise MurekaSongGenerationTimeoutError(f"Mureka song generation timed out for task {task_id}")

        if status == "cancelled":
            raise MurekaSongGenerationCancelledError(f"Mureka song generation cancelled for task {task_id}")

        return None
