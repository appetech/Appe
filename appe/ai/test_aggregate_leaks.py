import unittest
from unittest.mock import MagicMock, patch

from appe.ai import erpnext_tools, tools


class TestAggregateLeaks(unittest.TestCase):
	def test_count_uses_permitted_rows(self):
		fake = MagicMock()
		fake.get_list.return_value = ["A", "B"]
		with patch.object(tools, "frappe", fake), patch.object(tools, "_settings") as settings:
			settings.return_value.get_blocked_doctypes.return_value = set()
			self.assertEqual(tools._h_count_records({"doctype": "Task"}, {})["count"], 2)
		fake.db.count.assert_not_called()

	def test_restricted_user_gets_no_totals_of_other_companies(self):
		fake = MagicMock()
		fake.get_list.return_value = []
		with (
			patch.object(erpnext_tools, "frappe", fake),
			patch.object(erpnext_tools, "_ensure_capability"),
			patch.object(erpnext_tools, "_check_user_can"),
			patch.object(erpnext_tools, "_max_rows", return_value=50),
			patch.object(erpnext_tools, "_resolve_company", return_value="Mine"),
			patch.object(erpnext_tools, "_user_has_unrestricted_access", return_value=False),
		):
			out = erpnext_tools._h_outstanding_invoices({"company": "Mine"}, {})
		fake.db.sql.assert_not_called()
		self.assertNotIn("note", out)
