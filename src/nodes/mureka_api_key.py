""" ComfyUI node for Mureka API key input """

from __future__ import annotations

from typing import Any, Dict, Tuple


class MurekaApiKey:
    """ ComfyUI node for Mureka API key input """

    @classmethod
    def INPUT_TYPES(cls) -> Dict[str, Dict[str, Any]]:  # pylint: disable=invalid-name
        """ Define input types for the node """
        return {
            "required": {
                "api_key": (
                    "STRING",
                    {"default": "<Mureka API Key>", "password": True},
                ),
            }
        }

    RETURN_TYPES = ("MUREKA_API_KEY",)
    RETURN_NAMES = ("api_key",)
    FUNCTION = "get_api_key"
    CATEGORY = "audio/mureka"

    def get_api_key(self, api_key: str) -> Tuple[str]:
        """ Return the API key for use by other Mureka nodes """
        return (api_key,)


NODE_CLASS_MAPPINGS = {
    "Mureka API Key": MurekaApiKey,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "Mureka API Key": "Mureka API Key",
}

__all__ = [
    "MurekaApiKey",
    "NODE_CLASS_MAPPINGS",
    "NODE_DISPLAY_NAME_MAPPINGS",
]
