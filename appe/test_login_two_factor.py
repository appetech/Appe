import unittest
from unittest.mock import MagicMock, patch

from appe import appe_api

USER = "ann@x.com"


class TestLoginTwoFactor(unittest.TestCase):
	def login(self, endpoint, form, issued_for=None, confirmed=False, enabled=True):
		fake = MagicMock()
		fake.db.count.return_value = 1
		fake.db.get_all.return_value = [MagicMock()]
		fake.db.get_all.return_value[0].name = USER
		fake.local.response = {"tmp_id": "abc"}
		fake.form_dict = form
		with (
			patch.object(appe_api, "frappe", fake),
			patch.object(appe_api, "should_run_2fa", return_value=enabled),
			patch.object(appe_api, "authenticate_for_2factor") as send,
			patch.object(appe_api, "get_cached_user_pass", return_value=(issued_for, "pwd")),
			patch.object(appe_api, "confirm_otp_token", return_value=confirmed),
			patch.object(appe_api, "generate_keys", return_value=("k", "s")) as keys,
		):
			endpoint(USER, "pwd")
		return fake.local.response["message"], send.called, keys.called

	def test_two_factor_is_enforced(self):
		for endpoint in (appe_api.login_user, appe_api.verifyOTP):
			message, sent, token = self.login(endpoint, {})
			self.assertEqual((message["type"], message["data"]["tmp_id"]), ("two_factor", "abc"))
			self.assertTrue(sent)
			self.assertFalse(token)

			otp = {"otp": "123456", "tmp_id": "abc"}
			self.assertTrue(self.login(endpoint, otp, issued_for=USER, confirmed=True)[2])
			self.assertFalse(self.login(endpoint, otp, issued_for=USER, confirmed=False)[2])
			# a valid code that was issued for somebody else's login
			self.assertFalse(self.login(endpoint, otp, issued_for="eve@x.com", confirmed=True)[2])

			self.assertTrue(self.login(endpoint, {}, enabled=False)[2])
