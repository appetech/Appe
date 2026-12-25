import unittest
from unittest.mock import MagicMock, patch

import frappe

from appe import appe_ecommerce, appe_ecommerce1

ITEM = {
	"item_code": "PEN",
	"item_name": "Pen",
	"uom": "Nos",
	"rate": 10,
	"uoms": [{"uom": "Box", "conversion_factor": 12}, {"uom": "Pack", "conversion_factor": 5, "rate": 45}],
}


class TestOrderPrices(unittest.TestCase):
	def price(self, **line):
		with patch.object(appe_ecommerce, "get_item", return_value=ITEM):
			return appe_ecommerce._priced_cart([{"item_code": "PEN", "qty": 2, **line}])[0]["rate"]

	def test_client_rate_is_ignored(self):
		self.assertEqual(self.price(rate=0.01), 10)
		self.assertEqual(self.price(rate=0.01, uom="Box"), 120)
		self.assertEqual(self.price(rate=0.01, uom="Pack"), 45)

	def test_bad_quantity_is_not_ordered(self):
		for qty in (0, -1, "nan", "inf"):
			with self.assertRaises(frappe.ValidationError):
				self.price(qty=qty)

	def test_unknown_uom_is_refused(self):
		with self.assertRaises(frappe.ValidationError):
			self.price(uom="Pallet")

	def test_both_order_endpoints_use_catalogue_price(self):
		for module in (appe_ecommerce, appe_ecommerce1):
			for erpnext in (True, False):
				fake = MagicMock()
				fake.get_doc.side_effect = lambda d: MagicMock(as_dict=lambda: d, **{"get.side_effect": d.get})
				with (
					patch.object(appe_ecommerce, "get_item", return_value=ITEM),
					patch.object(module, "frappe", fake),
					patch.object(module, "_user", return_value="eve@x.com"),
					patch.object(module, "_erpnext_installed", return_value=erpnext),
					patch.object(module, "_ensure_erpnext_fields"),
					patch.object(module, "_customer_for"),
					patch.object(module, "_as_administrator", side_effect=lambda fn: fn()),
					patch.object(module, "_map_sales_order"),
				):
					module.place_order(items=[{"item_code": "PEN", "qty": 2, "rate": 0.01}])
				payload = fake.get_doc.call_args.args[0]
				self.assertEqual(payload["items"][0]["rate"], 10, (module.__name__, erpnext))
