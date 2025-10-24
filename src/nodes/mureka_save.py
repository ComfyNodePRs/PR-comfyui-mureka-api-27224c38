""" ComfyUI node for saving Mureka generation results """

from __future__ import annotations

import os
from typing import Any, Dict

from mureka.shared import GenerationResult, GenerationContent  # type: ignore  # pylint: disable=import-error
from mureka.retrieval import RetrievalClient  # type: ignore  # pylint: disable=import-error


class MurekaSave:
    """ ComfyUI node for saving Mureka generation results """

    @classmethod
    def INPUT_TYPES(cls) -> Dict[str, Dict[str, Any]]:  # pylint: disable=invalid-name
        """ Define input types for the node """
        return {
            "required": {
                "filename_prefix": (
                    "STRING",
                    {
                        "default": "audio/ComfyUI",
                        "multiline": False,
                    },
                ),
                "file_format": (
                    "COMBO",
                    {
                        "default": "mp3",
                        "options": ["mp3", "flac", "all"],
                    },
                ),
                "result": ("MUREKA_GENERATION_RESULT", {}),
            }
        }

    RETURN_TYPES = ()
    RETURN_NAMES = ()
    FUNCTION = "save"
    CATEGORY = "audio/mureka"
    OUTPUT_NODE = True

    def save(self, filename_prefix: str, file_format: str, result: GenerationResult) -> Dict[str, Any]:
        """ Save generation result files and metadata to ComfyUI output directory """
        try:
            # Get ComfyUI output directory
            base_path = _get_output_directory()

            # Save files and metadata
            client = RetrievalClient()
            results = client.save_generation_result(result, base_path, filename_prefix, file_format)
            return {"ui": {"mureka": GenerationContent.serialize_list(results)}}

        except (OSError, RuntimeError):
            # Return empty results on error
            return {"ui": {"mureka": []}}


def _get_output_directory() -> str:
    """ Get ComfyUI output directory with fallback """
    try:
        # Try to import ComfyUI's folder_paths
        import folder_paths  # pylint: disable=import-outside-toplevel
        return folder_paths.get_output_directory()
    except ImportError:
        # Fallback for testing or if ComfyUI not available
        return os.path.join(os.getcwd(), "output")


NODE_CLASS_MAPPINGS = {
    "Mureka Save": MurekaSave,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "Mureka Save": "Mureka Save",
}

__all__ = [
    "MurekaSave",
    "NODE_CLASS_MAPPINGS",
    "NODE_DISPLAY_NAME_MAPPINGS",
]
