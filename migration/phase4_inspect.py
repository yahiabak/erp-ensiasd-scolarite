"""Read-only Phase 4 inspection for the project's Odoo database.

Run with odoo-bin shell and --shell-file while Ensiasd_ERP is selected.
"""

assert env.cr.dbname == "Ensiasd_ERP", "Refusing to inspect a database other than Ensiasd_ERP"

modules = env["ir.module.module"].sudo().search([
    ("name", "in", ["contacts", "hr", "calendar", "website_slides"]),
], order="name")
print("DATABASE", env.cr.dbname)
print("TARGET_MODULES", [(module.name, module.state, module.latest_version) for module in modules])

for model_name, names in {
    "res.partner": ["name", "ref", "email", "phone", "company_type"],
    "hr.employee": ["name", "work_contact_id", "work_email", "work_phone", "user_id"],
    "calendar.event": ["name", "start", "stop", "user_id", "partner_ids", "privacy"],
    "slide.channel": ["name", "description", "visibility", "enroll", "website_published", "user_id"],
    "slide.slide": ["name", "channel_id", "slide_type", "is_published", "sequence"],
}.items():
    if model_name not in env.registry.models:
        print("MODEL", model_name, "ABSENT")
        continue
    model = env[model_name].sudo()
    field_info = {
        name: {
            "type": model._fields[name].type,
            "required": model._fields[name].required,
            "readonly": model._fields[name].readonly,
        }
        for name in names if name in model._fields
    }
    required_fields = [name for name, field in model._fields.items() if field.required]
    print("MODEL", model_name, "count", model.search_count([]), "required", required_fields, "fields", field_info)

print("USER_COUNT", env["res.users"].sudo().search_count([]))
