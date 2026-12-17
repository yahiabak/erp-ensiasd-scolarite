"""Read-only inspection script; run with odoo-bin shell --shell-file."""

assert env.cr.dbname == "Ensiasd_ERP", "Refusing to inspect a database other than Ensiasd_ERP"
modules = env["ir.module.module"].sudo().search([("state", "=", "installed")], order="name")
print("DATABASE", env.cr.dbname)
print("INSTALLED_MODULES", [(m.name, m.latest_version) for m in modules])
for model_name in (
    "academic.program", "academic.student", "academic.professor", "academic.module",
    "academic.schedule", "academic.assessment", "academic.grade",
    "academic.course", "academic.summary",
):
    model = env["ir.model"].sudo().search([("model", "=", model_name)], limit=1)
    count = env[model_name].sudo().search_count([]) if model else None
    print("MODEL", model_name, "present" if model else "absent", "count", count)
