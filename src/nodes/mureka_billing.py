""" ComfyUI node for Mureka billing information """

from __future__ import annotations

from typing import Any, Dict

try:
    from comfy.comfy_types.node_typing import IO  # type: ignore  # pylint: disable=import-error
except ImportError:
    IO = None

from mureka.accounts import AccountsClient  # type: ignore  # pylint: disable=import-error


class MurekaBilling:
    """ ComfyUI node for Mureka billing information """

    @classmethod
    def INPUT_TYPES(cls) -> Dict[str, Dict[str, Any]]:  # pylint: disable=invalid-name
        """ Define input types for the node """
        return {
            "required": {
                "api_key": ("MUREKA_API_KEY", {}),
            },
            "optional": {
                "*": (IO.ANY, {}),
            }
        }

    RETURN_TYPES = ()
    RETURN_NAMES = ("billing",)
    FUNCTION = "fetch_billing"
    OUTPUT_NODE = True
    CATEGORY = "audio/mureka"

    def fetch_billing(self, api_key: str, **kwargs) -> dict:  # pylint: disable=unused-argument
        """ Fetch billing information from Mureka API """
        try:
            client = AccountsClient(api_key=api_key)
            billing_info = client.get_billing_info()
        except Exception as e:  # pylint: disable=broad-exception-caught
            billing_info = f"Error: {str(e)}"

        # Return only UI display - no chaining output
        return {"ui": {"text": (billing_info,)}}


NODE_CLASS_MAPPINGS = {
    "Mureka Billing": MurekaBilling,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "Mureka Billing": "Mureka Billing",
}

__all__ = [
    "MurekaBilling",
    "NODE_CLASS_MAPPINGS",
    "NODE_DISPLAY_NAME_MAPPINGS",
]
