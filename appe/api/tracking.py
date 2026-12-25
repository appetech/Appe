import frappe


@frappe.whitelist()
def get_employee_tracking(employee, date):
    # Location history: only the employee themselves or someone allowed to read the employee record.
    doctype = "Employee" if "erpnext" in frappe.get_installed_apps() else "Appe Employee"
    if frappe.db.get_value(doctype, employee, "user_id") != frappe.session.user:
        frappe.has_permission(doctype, "read", doc=employee, throw=True)

    doc = frappe.get_doc(
        "Employee Route Summary",
        {
            "employee": employee,
            "summary_date": date
        }
    )

    return {
        "employee": doc.employee,
        "date": doc.summary_date,
        "distance": doc.total_distance_km,
        "points": doc.total_points,
        "activities": doc.total_activities,
        "start_time": doc.start_time,
        "end_time": doc.end_time,
        "route_geojson": doc.route_geojson,
        "timeline_json": doc.timeline_json
    }