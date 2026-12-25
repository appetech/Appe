# Copyright (c) 2025, kamesh3928@gmail.com and Contributors
# See license.txt

import unittest
from unittest.mock import MagicMock, patch

import frappe

from appe import appe_api
from appe.appe.doctype.appe_chat import appe_chat


class TestAppeChat(unittest.TestCase):
	def setUp(self):
		self.frappe = MagicMock(PermissionError=frappe.PermissionError, ValidationError=frappe.ValidationError)
		self.frappe.session.user = "eve@x.com"
		self.frappe.get_roles.return_value = ["Employee"]
		self.frappe.throw.side_effect = lambda msg, exc=frappe.ValidationError: (_ for _ in ()).throw(exc(msg))
		for module in (appe_api, appe_chat):
			patcher = patch.object(module, "frappe", self.frappe)
			patcher.start()
			self.addCleanup(patcher.stop)

	def test_cannot_read_other_peoples_chat(self):
		with self.assertRaises(frappe.PermissionError):
			appe_api.get_chat_messages("ann@x.com", "bob@x.com")
		self.frappe.get_all.assert_not_called()
		self.assertTrue(appe_api.get_chat_messages("ann@x.com", "eve@x.com")["status"])

	def test_sender_is_forced_and_message_is_not_broadcast(self):
		self.frappe.get_doc.side_effect = lambda d: MagicMock(get=d.get, as_dict=lambda: d)
		out = appe_api.receive_message(sender="ann@x.com", receiver="bob@x.com", message="hi")
		self.assertEqual(out["message"]["sender"], "eve@x.com")
		users = {c.kwargs.get("user") for c in self.frappe.publish_realtime.call_args_list}
		self.assertEqual(users, {"eve@x.com", "bob@x.com"})

	def test_document_permission(self):
		chat = {"sender": "ann@x.com", "receiver": "bob@x.com"}
		self.assertFalse(appe_chat.has_permission(chat, "read", "eve@x.com"))
		self.assertTrue(appe_chat.has_permission(chat, "read", "bob@x.com"))
		self.assertFalse(appe_chat.has_permission(chat, "delete", "bob@x.com"))
		for members in ('["bob@x.com", "eve@x.com"]', "bob@x.com, eve@x.com"):
			group = {"sender": "ann@x.com", "group": 1, "group_receivers": members}
			self.assertTrue(appe_chat.has_permission(group, "read", "eve@x.com"))
			self.assertFalse(appe_chat.has_permission(group, "read", "e@x.com"))

	def test_validate_blocks_spoofing_and_tampering(self):
		def check(sender, new, changed=()):
			doc = MagicMock(sender=sender)
			doc.is_new.return_value = new
			doc.has_value_changed.side_effect = lambda f: f in changed
			appe_chat.AppeChat.validate(doc)

		check("eve@x.com", True)
		check("ann@x.com", False, ["seen_time"])
		for args in (("ann@x.com", True), ("ann@x.com", False, ["message"]), ("eve@x.com", False, ["sender"])):
			with self.assertRaises(frappe.PermissionError):
				check(*args)
