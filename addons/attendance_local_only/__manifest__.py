{
    "name": "Attendance Local Only",
    "version": "1.0",
    "category": "Human Resources",
    "summary": "Restrict attendance to company network and provide API for mobile app",
    "description": """
Attendance module for Odoo 17.
- Restrict check-in/check-out to company network.
- Provide API for mobile app login and attendance.
""",
    "author": "Islam Sayed",
    "depends": ["hr_attendance"],
    "data": [
        "security/ir.model.access.csv",
    ],
    "installable": True,
    "application": False,
    "license": "LGPL-3",
}
