""" ComfyUI node for Mureka instrumental generation """

from __future__ import annotations

from typing import Any, Dict, Tuple

try:
    from mureka.instrumental import InstrumentalClient  # type: ignore  # pylint: disable=import-error
    from mureka.shared import GenerationResult  # type: ignore  # pylint: disable=import-error
except ImportError:
    from ..mureka.instrumental import InstrumentalClient  # type: ignore  # pylint: disable=import-error
    from ..mureka.shared import GenerationResult  # type: ignore  # pylint: disable=import-error

try:
    from .shared.generator import Generator  # type: ignore  # pylint: disable=import-error
except ImportError:
    from shared.generator import Generator  # type: ignore  # pylint: disable=import-error



class MurekaInstrumental(Generator):
    """ ComfyUI node for Mureka instrumental generation """

    @classmethod
    def INPUT_TYPES(cls) -> Dict[str, Dict[str, Any]]:  # pylint: disable=invalid-name
        """ Define input types for the node """
        return {
            "required": {
                "instrumental": ("MUREKA_INSTRUMENTAL", {}),
                "model": (
                    "COMBO",
                    {
                        "default": "auto",
                        "options": ["auto", "mureka-6", "mureka-7.5"],
                    },
                ),
                "api_key": ("MUREKA_API_KEY", {}),
            }
        }

    RETURN_TYPES = ("MUREKA_GENERATION_RESULT",)
    RETURN_NAMES = ("result",)
    FUNCTION = "generate"
    CATEGORY = "audio/mureka"

    def generate(self, instrumental: str, model: str, api_key: str) -> Tuple[GenerationResult]:
        """ Generate instrumental using Mureka API """
        client = InstrumentalClient(api_key=api_key)

        task_id = client.generate_instrumental(prompt=instrumental, model=model)
        result = self.wait_for_completion(
            check_callback=lambda: client.check_task_status(task_id)
        )

        # Task completed successfully
        return (result,)


NODE_CLASS_MAPPINGS = {
    "Mureka Instrumental": MurekaInstrumental,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "Mureka Instrumental": "Mureka Instrumental",
}

__all__ = [
    "MurekaInstrumental",
    "NODE_CLASS_MAPPINGS",
    "NODE_DISPLAY_NAME_MAPPINGS",
]
