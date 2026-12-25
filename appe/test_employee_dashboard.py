import unittest
from unittest.mock import MagicMock, patch

from appe import appe_api


class TestEmployeeDashboard(unittest.TestCase):
	def test_employee_gets_data_and_non_employee_does_not(self):
		for employees, expected in (([{"name": "EMP-1"}], True), ([], False)):
			fake = MagicMock()
			fake.get_list.return_value = employees
			with patch.object(appe_api, "frappe", fake):
				appe_api.gettasks_and_request_and_attendancedata()
			self.assertEqual(fake.response.message["status"], expected)

	def test_coordinates_are_not_written_to_the_error_log(self):
		fake = MagicMock()
		fake.form_dict = {"locations": []}
		with patch.object(appe_api, "frappe", fake):
			appe_api.storelocation()
		fake.log_error.assert_not_called()
