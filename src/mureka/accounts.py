""" Mureka accounts and billing client functionality """

from __future__ import annotations

from typing import Any

from .shared import MurekaClient


__all__ = [
    "AccountsClient",
]


class AccountsClient(MurekaClient):
    """ Class client for Mureka accounts/billing operations """

    BILLING_PATH: str = "/v1/account/billing"

    def get_billing_info(self) -> str:
        """ Get billing information and return formatted string """
        billing_data = self.make_request(self.BILLING_PATH)

        balance = billing_data.get("balance", 0)
        total_recharge = billing_data.get("total_recharge", 0)
        total_spending = billing_data.get("total_spending", 0)
        concurrency_limit = billing_data.get("concurrent_request_limit", 0)

        lines = [
            f"Current Balance: {self._format_currency(balance)}",
            f"Total Recharge: {self._format_currency(total_recharge)}",
            f"Total Spend: {self._format_currency(total_spending)}",
            f"Concurrency Limit: {concurrency_limit}",
        ]

        return "\n".join(lines)


    def _format_currency(self, cents: Any) -> str:
        """ Convert cents to formatted dollar string """
        try:
            cents_int = int(cents)
            return f"${cents_int / 100:.2f}"
        except (ValueError, TypeError):
            return "N/A"
