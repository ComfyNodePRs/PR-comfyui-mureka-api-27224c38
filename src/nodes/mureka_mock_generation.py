""" ComfyUI node for Mureka mock generation testing """

from __future__ import annotations

from typing import Any, Dict, Tuple

from mureka.shared import GenerationResult  # type: ignore  # pylint: disable=import-error


class MurekaMockGeneration:
    """ Mock generation node that parses JSON text into a GenerationResult object """

    @classmethod
    def INPUT_TYPES(cls) -> Dict[str, Dict[str, Any]]:  # pylint: disable=invalid-name
        """ Define input types for the node """
        return {
            "required": {
                "json_text": (
                    "STRING",
                    {
                        "multiline": True,
                        "default": "",
                    },
                ),
            }
        }

    RETURN_TYPES = ("MUREKA_GENERATION_RESULT",)
    RETURN_NAMES = ("result",)
    FUNCTION = "parse"
    CATEGORY = "audio/mureka"

    def parse(self, json_text: str) -> Tuple[GenerationResult]:
        """ Parse and validate JSON text as a GenerationResult object """
        return (GenerationResult.model_validate_json(json_text),)


NODE_CLASS_MAPPINGS = {
    "Mureka Mock Generation": MurekaMockGeneration,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "Mureka Mock Generation": "Mureka Mock Generation",
}

__all__ = [
    "MurekaMockGeneration",
    "NODE_CLASS_MAPPINGS",
    "NODE_DISPLAY_NAME_MAPPINGS",
]
