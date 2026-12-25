import unittest
from unittest.mock import MagicMock, patch

from appe import appe_api


class TestCheckinStatus(unittest.TestCase):
	def test_failed_checkin_is_not_reported_as_success(self):
		fake = MagicMock()
		fake.get_doc.side_effect = Exception("no employee")
		with patch.object(appe_api, "frappe", fake):
			appe_api.employee_checkin()
		self.assertEqual(fake.response.message, {"status": False, "message": "no employee"})
