import unittest
from unittest.mock import MagicMock, patch

from appe import appe_api


class TestLeaveBalance(unittest.TestCase):
	def test_no_invented_balances_without_leave_records(self):
		fake = MagicMock()
		fake.get_installed_apps.return_value = ["frappe", "appe"]
		fake.db.exists.return_value = None
		with patch.object(appe_api, "frappe", fake):
			out = appe_api.leave_balance()
		self.assertTrue(out["status"])
		self.assertEqual(out["data"], [])
