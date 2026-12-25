import json
import os
import unittest
from unittest.mock import MagicMock, patch

from appe.api import tasks, tracking

DOCTYPE = "Appe Employee Route Summary"


class TestRouteTracking(unittest.TestCase):
	def test_summary_covers_one_day_and_uses_existing_doctype(self):
		row = MagicMock(latitude="13.0", longitude="80.0", timestamp="2026-01-02 09:00:00")
		fake = MagicMock()
		fake.get_all.side_effect = [[row], []]
		fake.db.exists.return_value = None
		with patch.object(tasks, "frappe", fake):
			tasks.process_employee("EMP-1", "2026-01-02")
		filters = fake.get_all.call_args_list[0].kwargs["filters"]
		self.assertIn(["timestamp", ">=", "2026-01-02 00:00:00"], filters)
		self.assertIn(["timestamp", "<=", "2026-01-02 23:59:59"], filters)
		fake.new_doc.assert_called_once_with(DOCTYPE)

	def test_endpoint_only_reads_fields_the_doctype_has(self):
		folder = "appe_employee_route_summary"
		path = os.path.join(os.path.dirname(__file__), "appe", "doctype", folder, folder + ".json")
		with open(path, encoding="utf-8") as f:
			doctype = json.load(f)
		doc = MagicMock(spec=[field["fieldname"] for field in doctype["fields"]])
		fake = MagicMock()
		fake.get_doc.return_value = doc
		with patch.object(tracking, "frappe", fake):
			tracking.get_employee_tracking("EMP-1", "2026-01-02")
		self.assertEqual(fake.get_doc.call_args.args[0], doctype["name"])
