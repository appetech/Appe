import unittest
from unittest.mock import MagicMock, patch

from appe import appe_api


class TestSendOTP(unittest.TestCase):
	def test_does_not_claim_an_otp_was_sent(self):
		fake = MagicMock()
		fake.local.response = {}
		with patch.object(appe_api, "frappe", fake):
			appe_api.sendOTP()
		self.assertFalse(fake.local.response["message"]["status"])
