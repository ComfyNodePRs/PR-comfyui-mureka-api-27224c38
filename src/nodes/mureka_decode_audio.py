""" Mureka Decode Audio node for ComfyUI """

from __future__ import annotations

from typing import Any, Dict, Tuple

try:
    from mureka.decode import DecodeClient  # type: ignore  # pylint: disable=import-error
    from mureka.shared import GenerationResult  # type: ignore  # pylint: disable=import-error
except ImportError:
    from ..mureka.decode import DecodeClient  # type: ignore  # pylint: disable=import-error
    from ..mureka.shared import GenerationResult  # type: ignore  # pylint: disable=import-error


class MurekaDecodeAudio:
    """ Decode Mureka generation result into ComfyUI AUDIO format """

    @classmethod
    def INPUT_TYPES(cls) -> Dict[str, Dict[str, Any]]:  # pylint: disable=invalid-name
        """ Define input types for the node """
        return {
            "required": {
                "result": ("MUREKA_GENERATION_RESULT", {}),
            }
        }

    RETURN_TYPES = ("AUDIO",)
    RETURN_NAMES = ("audio",)
    FUNCTION = "decode"
    CATEGORY = "audio/mureka"

    def decode(self, result: GenerationResult) -> Tuple[Dict[str, Any]]:
        """ Decode generation result into ComfyUI AUDIO format """
        client = DecodeClient()
        audio = client.decode_audio(result)

        return (audio,)


NODE_CLASS_MAPPINGS = {
    "Mureka Decode Audio": MurekaDecodeAudio,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "Mureka Decode Audio": "Mureka Decode Audio",
}

__all__ = [
    "MurekaDecodeAudio",
    "NODE_CLASS_MAPPINGS",
    "NODE_DISPLAY_NAME_MAPPINGS",
]
