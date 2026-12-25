# Copyright (c) 2025, kamesh3928@gmail.com and contributors
# For license information, please see license.txt

import json

import frappe
from frappe import _
from frappe.model.document import Document

# What a recipient may not change on a message they received (they may still set seen_time etc.).
SENDER_ONLY_FIELDS = (
	"receiver",
	"group",
	"group_receivers",
	"message",
	"message_type",
	"reply_from",
	"latitude",
	"longitude",
	"location",
)


class AppeChat(Document):
	def validate(self):
		"""Runs for every write path (API, REST, desk), even with ignore_permissions."""
		if is_chat_admin():
			return
		user = frappe.session.user
		if self.is_new():
			allowed = self.sender == user
		elif self.has_value_changed("sender"):
			allowed = False
		else:
			allowed = self.sender == user or not any(self.has_value_changed(f) for f in SENDER_ONLY_FIELDS)
		if not allowed:
			frappe.throw(_("You can only send or edit your own messages"), frappe.PermissionError)


def is_chat_admin(user=None):
	return "System Manager" in frappe.get_roles(user or frappe.session.user)


def group_members(value):
	"""group_receivers is free text: accept a JSON list or a comma separated string of users."""
	if isinstance(value, str):
		try:
			value = json.loads(value)
		except ValueError:
			value = value.split(",")
	if not isinstance(value, list):
		return set()
	return {v.strip() for v in value if isinstance(v, str) and v.strip()}


def participants(doc):
	users = {doc.get("sender"), doc.get("receiver")}
	if int(doc.get("group") or 0):
		users |= group_members(doc.get("group_receivers"))
	return {u for u in users if u}


def has_permission(doc, ptype=None, user=None):
	user = user or frappe.session.user
	# validate() enforces the sender on create
	if ptype == "create" or is_chat_admin(user):
		return True
	if ptype == "delete":
		return doc.get("sender") == user
	return user in participants(doc)


def get_permission_query_conditions(user=None):
	user = user or frappe.session.user
	if is_chat_admin(user):
		return ""
	me = frappe.db.escape(user)
	members = "ifnull(`tabAppe Chat`.`group_receivers`, '')"
	for char in ("[", "]", '"', " ", "\\n"):
		members = f"replace({members}, '{char}', '')"
	return (
		f"(`tabAppe Chat`.`sender` = {me} or `tabAppe Chat`.`receiver` = {me}"
		f" or (`tabAppe Chat`.`group` = 1 and find_in_set({me}, {members})))"
	)
