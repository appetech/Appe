import unittest
from unittest.mock import MagicMock, patch

import frappe

from appe import appe_api


class TestLoginKeys(unittest.TestCase):
	def login(self, key, **get_password):
		user = MagicMock(api_key=key)
		user.get_password.configure_mock(**get_password)
		fake = MagicMock(ValidationError=frappe.ValidationError)
		fake.get_doc.return_value = user
		fake.generate_hash.return_value = "new"
		with patch.object(appe_api, "frappe", fake):
			return appe_api.generate_keys("ann@x.com"), user.save.called

	def test_existing_secret_is_reused(self):
		self.assertEqual(self.login("key", return_value="old"), (("key", "old"), False))

	def test_secret_is_created_when_missing_or_unreadable(self):
		self.assertEqual(self.login(None), (("new", "new"), True))
		self.assertEqual(self.login("key", return_value=None), (("key", "new"), True))
		self.assertEqual(self.login("key", side_effect=frappe.ValidationError), (("key", "new"), True))
