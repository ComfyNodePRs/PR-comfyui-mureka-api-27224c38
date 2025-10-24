""" ComfyUI node for Mureka text prompt input """

from __future__ import annotations

from typing import Any, Dict, Tuple


class MurekaTextPrompt:
    """ ComfyUI node for Mureka text prompt input """

    @classmethod
    def INPUT_TYPES(cls) -> Dict[str, Dict[str, Tuple[str, Dict[str, Any]]]]:  # pylint: disable=invalid-name
        """ Define input types for the node """
        return {
            "required": {
                "instrumental": (
                    "STRING",
                    {"default": "", "multiline": True, "placeholder": "Instrumental prompt"},
                ),
                "lyrics": (
                    "STRING",
                    {"default": "", "multiline": True, "placeholder": "Lyrics"},
                ),
            }
        }

    RETURN_TYPES = ("MUREKA_INSTRUMENTAL", "MUREKA_LYRICS")
    RETURN_NAMES = ("instrumental", "lyrics")
    FUNCTION = "emit"
    CATEGORY = "audio/mureka"

    def emit(self, instrumental: str, lyrics: str) -> Tuple[str, str]:
        """ Emit instrumental and lyrics text for Mureka generation """
        return instrumental, lyrics


NODE_CLASS_MAPPINGS = {
    "Mureka Text Prompt": MurekaTextPrompt,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "Mureka Text Prompt": "Mureka Text Prompt",
}

__all__ = [
    "MurekaTextPrompt",
    "NODE_CLASS_MAPPINGS",
    "NODE_DISPLAY_NAME_MAPPINGS",
]
