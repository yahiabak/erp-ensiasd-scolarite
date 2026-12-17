"""Configure standard Odoo apps from Phase 3 data, through the ORM.

Run from the project root with Odoo's shell on Ensiasd_ERP only. This script
creates contacts, professor employee cards, private exam/control calendar
events and private eLearning course shells. It never creates user accounts or
sends invitations. External IDs make reruns safe and value-checked.
"""

import csv
from datetime import date, datetime, time
from html import escape
from pathlib import Path

import pytz
from odoo import fields


DATABASE = "Ensiasd_ERP"
ROOT = Path.cwd().resolve()
STAGING = ROOT / "data" / "cleaned"
XMLID_MODULE = "academic_integrations"
EXPECTED_COUNTS = {
    "academic.student": 36,
    "academic.professor": 8,
    "academic.module": 12,
    "academic.assessment": 24,
}


def read_csv(filename):
    with (STAGING / filename).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def optional(value):
    return value if value not in (None, "") else False


def external_name(kind, key):
    return "phase4_%s_%s" % (kind, str(key).lower().replace("-", "_").replace(" ", "_"))


def values_equal(record, expected):
    for field_name, expected_value in expected.items():
        field = record._fields[field_name]
        actual = record[field_name]
        if field.type == "many2one":
            actual = actual.id or False
        elif field.type == "datetime" and actual:
            actual = fields.Datetime.to_string(actual)
            expected_value = fields.Datetime.to_string(expected_value)
        elif field.type == "date" and actual:
            actual = fields.Date.to_string(actual)
            expected_value = fields.Date.to_string(expected_value)
        if actual is False and expected_value is None:
            actual = None
        if actual != expected_value:
            return False, (field_name, actual, expected_value)
    return True, None


def create_or_verify(model_name, kind, key, natural_field, values):
    model = env[model_name].sudo()
    xml_name = external_name(kind, key)
    external = env["ir.model.data"].sudo().search([
        ("module", "=", XMLID_MODULE), ("name", "=", xml_name),
    ], limit=1)
    if external:
        if external.model != model_name:
            raise RuntimeError("External ID %s points to unexpected model %s" % (xml_name, external.model))
        record = model.browse(external.res_id).exists()
        if not record:
            raise RuntimeError("External ID %s points to a missing record" % xml_name)
        same, difference = values_equal(record, values)
        if not same:
            raise RuntimeError("Conflict for %s: %r" % (xml_name, difference))
        return record, False

    collision = model.search([(natural_field, "=", values[natural_field])], limit=1)
    if collision:
        raise RuntimeError("Natural key collision for %s.%s=%r" % (
            model_name, natural_field, values[natural_field],
        ))
    record = model.create(values)
    env["ir.model.data"].sudo().create({
        "module": XMLID_MODULE, "name": xml_name,
        "model": model_name, "res_id": record.id, "noupdate": True,
    })
    return record, True


def utc_datetime(day_text, time_text):
    local = pytz.timezone("Africa/Casablanca").localize(datetime.combine(
        date.fromisoformat(day_text), time.fromisoformat(time_text),
    ))
    return local.astimezone(pytz.UTC).replace(tzinfo=None)


def run():
    if env.cr.dbname != DATABASE:
        raise RuntimeError("Refusing database %r; only %r is allowed" % (env.cr.dbname, DATABASE))
    if not (STAGING / "Etudiants.csv").is_file():
        raise RuntimeError("Run this shell command from the project root")
    modules = env["ir.module.module"].sudo().search([
        ("name", "in", ["contacts", "hr", "calendar", "website_slides", "academic_integrations"]),
    ])
    states = {module.name: module.state for module in modules}
    required = {"contacts", "hr", "calendar", "website_slides", "academic_integrations"}
    missing = sorted(name for name in required if states.get(name) != "installed")
    if missing:
        raise RuntimeError("Install the required Phase 4 modules first: %s" % missing)

    students = read_csv("Etudiants.csv")
    professors = read_csv("Professeurs.csv")
    modules_src = read_csv("Modules_Filieres.csv")
    controls = read_csv("Calendrier_Controles.csv")
    exams = read_csv("Calendrier_Examens.csv")
    if (len(students), len(professors), len(modules_src), len(controls), len(exams)) != (36, 8, 12, 12, 12):
        raise RuntimeError("Unexpected Phase 3 staging counts")

    created = {name: 0 for name in (
        "res.partner.students", "res.partner.professors", "hr.employee",
        "calendar.event", "slide.channel",
    )}
    partner_for_code = {}
    professor_for_code = {}
    academic_module_for_code = {}
    academic_assessment_for_code = {}

    try:
        for professor in professors:
            code = professor["ID_Professeur"]
            academic = env["academic.professor"].sudo().search([("code", "=", code)], limit=1)
            if len(academic) != 1:
                raise RuntimeError("Missing academic professor %s" % code)
            contact_values = {
                "name": "%s %s" % (professor["Prenom"], professor["Nom"]),
                "ref": code, "type": "contact", "company_type": "person",
                "email": optional(professor["Email"]), "phone": optional(professor["Telephone"]),
            }
            contact, was_created = create_or_verify(
                "res.partner", "professor_contact", code, "ref", contact_values,
            )
            created["res.partner.professors"] += int(was_created)
            partner_for_code[code] = contact

            employee_values = {
                "name": academic.name, "company_id": env.company.id,
                "work_contact_id": contact.id,
                "work_email": optional(professor["Email"]),
                "work_phone": optional(professor["Telephone"]),
            }
            employee, was_created = create_or_verify(
                "hr.employee", "professor_employee", code, "work_contact_id", employee_values,
            )
            created["hr.employee"] += int(was_created)
            academic.write({"partner_id": contact.id, "employee_id": employee.id})
            professor_for_code[code] = academic

        for student in students:
            code = student["Code_Etudiant"]
            academic = env["academic.student"].sudo().search([("code", "=", code)], limit=1)
            if len(academic) != 1:
                raise RuntimeError("Missing academic student %s" % code)
            contact_values = {
                "name": "%s %s" % (student["Prenom"], student["Nom"]),
                "ref": code, "type": "contact", "company_type": "person",
                "email": optional(student["Email"]), "phone": optional(student["Telephone"]),
            }
            contact, was_created = create_or_verify(
                "res.partner", "student_contact", code, "ref", contact_values,
            )
            created["res.partner.students"] += int(was_created)
            academic.write({"partner_id": contact.id})
            partner_for_code[code] = contact

        module_source_by_code = {}
        for row in modules_src:
            code = row["Code_Module"]
            academic_module = env["academic.module"].sudo().search([("code", "=", code)], limit=1)
            if len(academic_module) != 1:
                raise RuntimeError("Missing academic module %s" % code)
            module_source_by_code[code] = row
            academic_module_for_code[code] = academic_module
            channel_values = {
                "name": "%s - %s" % (code, row["Nom_Module"]),
                "description_short": (
                    "<p>Filière %s - année %s - semestre %s. "
                    "Espace de cours privé, accès sur invitation.</p>"
                ) % (row["Code_Filiere"], row["Annee_Academique"], row["Semestre"]),
                "channel_type": "training", "visibility": "members", "enroll": "invite",
                "website_published": False, "allow_comment": False, "user_id": env.user.id,
                "academic_module_id": academic_module.id,
            }
            channel, was_created = create_or_verify(
                "slide.channel", "module_course", code, "academic_module_id", channel_values,
            )
            created["slide.channel"] += int(was_created)
            academic_module.write({"elearning_channel_id": channel.id})

        assessment_rows = []
        for filename, kind, id_field, date_field, rows in (
            ("Calendrier_Controles.csv", "control", "ID_Controle", "Date_Controle", controls),
            ("Calendrier_Examens.csv", "exam", "ID_Examen", "Date_Examen", exams),
        ):
            for row in rows:
                code = row[id_field]
                academic = env["academic.assessment"].sudo().search([("code", "=", code)], limit=1)
                if len(academic) != 1 or academic.assessment_type != kind:
                    raise RuntimeError("Missing or mismatched academic assessment %s" % code)
                module = academic_module_for_code[row["Code_Module"]]
                start = utc_datetime(row[date_field], row["Heure_Debut"])
                stop = utc_datetime(row[date_field], row["Heure_Fin"])
                instructor = professor_for_code[row["ID_Professeur_Cours"]]
                invigilator = professor_for_code.get(row["ID_Professeur_Surveillant"])
                personnel = "Professeur %s" % instructor.code
                if invigilator:
                    personnel += "; surveillant %s" % invigilator.code
                event_values = {
                    "name": "%s - %s %s - %s" % (
                        code, "Contrôle" if kind == "control" else "Examen",
                        row["Code_Module"], module.name,
                    ),
                    "description": "<p>%s</p>" % escape(
                        "Filière %s; %s; %s; année %s." % (
                            row["Code_Filiere"], personnel, module.name, row["Annee_Academique"],
                        )
                    ),
                    "start": start, "stop": stop,
                    "location": optional(row["Salle"]),
                    "user_id": env.user.id, "privacy": "confidential", "show_as": "busy",
                    "academic_assessment_id": academic.id,
                }
                event, was_created = create_or_verify(
                    "calendar.event", "assessment_event", code,
                    "academic_assessment_id", event_values,
                )
                created["calendar.event"] += int(was_created)
                academic.write({"calendar_event_id": event.id})
                academic_assessment_for_code[code] = academic
                assessment_rows.append((academic, event))

        for model_name, expected_count in EXPECTED_COUNTS.items():
            actual = env[model_name].sudo().search_count([])
            if actual != expected_count:
                raise RuntimeError("Unexpected %s count: %s (expected %s)" % (
                    model_name, actual, expected_count,
                ))
        linked_counts = {
            "students_with_contact": env["academic.student"].sudo().search_count([("partner_id", "!=", False)]),
            "professors_with_contact_and_employee": env["academic.professor"].sudo().search_count([
                ("partner_id", "!=", False), ("employee_id", "!=", False),
            ]),
            "modules_with_private_course": env["academic.module"].sudo().search_count([
                ("elearning_channel_id", "!=", False),
            ]),
            "assessments_with_calendar_event": env["academic.assessment"].sudo().search_count([
                ("calendar_event_id", "!=", False),
            ]),
        }
        expected_links = {
            "students_with_contact": 36,
            "professors_with_contact_and_employee": 8,
            "modules_with_private_course": 12,
            "assessments_with_calendar_event": 24,
        }
        if linked_counts != expected_links:
            raise RuntimeError("Unexpected integration link counts: %r" % linked_counts)
        published = env["slide.channel"].sudo().search_count([
            ("academic_module_id", "!=", False), ("website_published", "=", True),
        ])
        public = env["slide.channel"].sudo().search_count([
            ("academic_module_id", "!=", False), ("visibility", "!=", "members"),
        ])
        if published or public:
            raise RuntimeError("ENSIASD courses must remain unpublished and members-only")
        env.cr.commit()
    except Exception:
        env.cr.rollback()
        raise

    print("PHASE4_DATABASE", env.cr.dbname)
    print("PHASE4_CREATED_THIS_RUN", created)
    print("PHASE4_LINK_COUNTS", linked_counts)
    print("PHASE4_COURSE_ACCESS", {"published": published, "not_members_only": public})
    print("PHASE4_TOTALS", {
        "contacts": env["res.partner"].sudo().search_count([]),
        "employees": env["hr.employee"].sudo().search_count([]),
        "events": env["calendar.event"].sudo().search_count([]),
        "learning_courses": env["slide.channel"].sudo().search_count([]),
        "learning_contents": env["slide.slide"].sudo().search_count([]),
        "users": env["res.users"].sudo().search_count([]),
    })


run()
