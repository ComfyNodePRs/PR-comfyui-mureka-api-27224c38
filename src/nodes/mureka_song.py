""" ComfyUI node for Mureka song generation """

from __future__ import annotations

from typing import Any, Dict, Tuple

try:
    from mureka.song import SongClient  # type: ignore  # pylint: disable=import-error
    from mureka.shared import GenerationResult  # type: ignore  # pylint: disable=import-error
except ImportError:
    from ..mureka.song import SongClient  # type: ignore  # pylint: disable=import-error
    from ..mureka.shared import GenerationResult  # type: ignore  # pylint: disable=import-error

try:
    from .shared.generator import Generator  # type: ignore  # pylint: disable=import-error
except ImportError:
    from shared.generator import Generator  # type: ignore  # pylint: disable=import-error



class MurekaSong(Generator):
    """ ComfyUI node for Mureka song generation """

    @classmethod
    def INPUT_TYPES(cls) -> Dict[str, Dict[str, Any]]:  # pylint: disable=invalid-name
        """ Define input types for the node """
        return {
            "required": {
                "instrumental": ("MUREKA_INSTRUMENTAL", {}),
                "lyrics": ("MUREKA_LYRICS", {}),
                "model": (
                    "COMBO",
                    {
                        "default": "auto",
                        "options": ["auto", "mureka-6", "mureka-7.5", "mureka-o1"],
                    },
                ),
                "api_key": ("MUREKA_API_KEY", {}),
            }
        }

    RETURN_TYPES = ("MUREKA_GENERATION_RESULT",)
    RETURN_NAMES = ("result",)
    FUNCTION = "generate"
    CATEGORY = "audio/mureka"

    def generate(self, instrumental: str, lyrics: str, model: str, api_key: str) -> Tuple[GenerationResult]:
        """ Generate song using Mureka API """
        client = SongClient(api_key=api_key)

        task_id = client.generate_song(prompt=instrumental, lyrics=lyrics, model=model)
        result = self.wait_for_completion(
            check_callback=lambda: client.check_task_status(task_id)
        )

        # Task completed successfully
        return (result,)


NODE_CLASS_MAPPINGS = {
    "Mureka Song": MurekaSong,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "Mureka Song": "Mureka Song",
}

__all__ = [
    "MurekaSong",
    "NODE_CLASS_MAPPINGS",
    "NODE_DISPLAY_NAME_MAPPINGS",
]
