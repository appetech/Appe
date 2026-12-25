import unittest
from unittest.mock import MagicMock, patch

import frappe

from appe import appe_shop_api
from appe.api import tracking
from appe.appe.doctype.appe_report import appe_report


class TestDataAccess(unittest.TestCase):
	def fake(self, linked):
		fake = MagicMock()
		fake.session.user = "eve@x.com"
		fake.db.get_value.return_value = linked
		fake.has_permission.side_effect = frappe.PermissionError("no")
		return fake

	def test_other_employees_route_is_refused(self):
		with patch.object(tracking, "frappe", self.fake("ann@x.com")):
			with self.assertRaises(frappe.PermissionError):
				tracking.get_employee_tracking("EMP-1", "2026-01-01")
		with patch.object(tracking, "frappe", self.fake("eve@x.com")):
			tracking.get_employee_tracking("EMP-2", "2026-01-01")

	def test_other_customers_prices_are_refused(self):
		fake = self.fake("Eve Ltd")
		fake.form_dict = {"customer": "Ann Ltd"}
		with patch.object(appe_shop_api, "frappe", fake):
			appe_shop_api.search_item_details()
		self.assertFalse(fake.response.message["status"])
		fake.get_all.assert_not_called()

	def test_integration_token_is_not_used_for_everyone(self):
		with patch.object(appe_report, "frappe", self.fake(None)), patch.object(appe_report, "requests") as http:
			with self.assertRaises(frappe.PermissionError):
				appe_report.get_third_party_reports("remote")
		http.get.assert_not_called()
