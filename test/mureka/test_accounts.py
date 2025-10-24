""" Tests for Mureka accounts client """

import unittest
from unittest.mock import Mock, patch

import pytest

from src.mureka.accounts import AccountsClient  # type: ignore  # pylint: disable=import-error


class TestAccountsClient(unittest.TestCase):
    """ Test AccountsClient specific functionality """

    def setUp(self) -> None:
        """ Set up test client """
        self.api_key = "test_api_key"
        self.client = AccountsClient(api_key=self.api_key)

    def test_invalid_api_key_real_call(self) -> None:
        """ Test handling of invalid API key with real API call """
        client = AccountsClient(api_key="invalid_dummy_key")

        with self.assertRaises(RuntimeError) as context:
            client.get_billing_info()

        # The API returns proper JSON error for invalid keys
        self.assertIn("Invalid Authentication", str(context.exception))

    @patch.object(AccountsClient, 'make_request')
    def test_missing_billing_fields(self, mock_make_request: Mock) -> None:
        """ Test handling of response missing required billing fields """
        mock_make_request.return_value = {
            "account_id": 101674056220673,
            "trace_id": "36c94093e5d5e98b8fd583218affe294"
        }

        result = self.client.get_billing_info()

        # Should handle missing fields by setting them to 0
        self.assertIn("Current Balance: $0.00", result)
        self.assertIn("Total Recharge: $0.00", result)
        self.assertIn("Total Spend: $0.00", result)
        self.assertIn("Concurrency Limit: 0", result)

    @patch.object(AccountsClient, 'make_request')
    def test_complete_billing_response(self, mock_make_request: Mock) -> None:
        """ Test handling of complete billing response """
        mock_make_request.return_value = {
            "balance": 1500,
            "total_recharge": 5000,
            "total_spending": 3500,
            "concurrent_request_limit": 3
        }

        result = self.client.get_billing_info()

        self.assertIn("Current Balance: $15.00", result)
        self.assertIn("Total Recharge: $50.00", result)
        self.assertIn("Total Spend: $35.00", result)
        self.assertIn("Concurrency Limit: 3", result)


@pytest.mark.skip(reason="Real call test, requires authentication - skip in regular test runs")
def test_valid_api_key_real_call(authentication) -> None:
    """ Test that valid API key works with real API call """
    client = AccountsClient(api_key=authentication["mureka"])

    # This should succeed without raising an exception
    result = client.get_billing_info()

    # Verify we get a formatted billing info string
    assert isinstance(result, str)
    assert "Current Balance:" in result
    assert "Total Recharge:" in result
    assert "Total Spend:" in result
    assert "Concurrency Limit:" in result


if __name__ == "__main__":
    unittest.main()
