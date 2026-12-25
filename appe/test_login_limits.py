import unittest
from unittest.mock import MagicMock, patch

from appe import appe_api


class TestLoginLimits(unittest.TestCase):
	def test_failed_login_goes_through_login_manager(self):
		for endpoint in (appe_api.login_user, appe_api.verifyOTP):
			fake = MagicMock()
			fake.db.count.return_value = 1
			fake.local.response = {}
			fake.local.login_manager.authenticate.side_effect = Exception("Account locked")
			with patch.object(appe_api, "frappe", fake), patch.object(appe_api, "generate_keys") as keys:
				endpoint("ann@x.com", "guess")
			self.assertEqual(fake.local.response["message"], {"status": False, "message": "Account locked"})
			keys.assert_not_called()

	def test_unknown_user_gets_an_answer(self):
		fake = MagicMock()
		fake.db.count.return_value = 0
		fake.local.response = {}
		with patch.object(appe_api, "frappe", fake):
			appe_api.login_user("nobody", "x")
		self.assertEqual(fake.local.response["message"]["message"], "User Not Exists")
