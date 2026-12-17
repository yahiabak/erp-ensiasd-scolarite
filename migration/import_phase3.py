"""Import Phase 3 staging CSVs through Odoo's ORM into Ensiasd_ERP only.

Run with:
  odoo-bin shell -c <active odoo.conf> -d Ensiasd_ERP --shell-file <this file> --no-http

The importer uses stable external IDs, refuses conflicting existing records, and
rolls the whole import back if any source/reference/count check fails.
"""

import csv
from datetime import date
from pathlib import Path

from odoo import fields


DATABASE = "Ensiasd_ERP"
ROOT = Path.cwd().resolve()
if not (ROOT / "data" / "cleaned").is_dir():
    raise RuntimeError("Lancez le shell Odoo depuis la racine du projet ERP.")
STAGING = ROOT / "data" / "cleaned"
XMLID_MODULE = "academic_records"
EXPECTED = {
    "academic.program": 2,
    "academic.professor": 8,
    "academic.student": 36,
    "academic.module": 12,
    "academic.schedule": 24,
    "academic.assessment": 24,
    "academic.grade": 216,
}


def read_csv(filename):
    with (STAGING / filename).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def optional(value):
    return value if value not in (None, "") else False


def number(value):
    return float(value) if value not in (None, "") else 0.0


def source_row(row):
    return int(row["Ligne_Source"])


def values_equal(record, expected):
    for field_name, expected_value in expected.items():
        field = record._fields[field_name]
        actual = record[field_name]
        if field.type == "many2one":
            actual = actual.id or False
        elif field.type == "date" and actual:
            actual = fields.Date.to_string(actual)
            expected_value = fields.Date.to_string(expected_value)
        elif field.type == "float":
            actual = round(actual or 0.0, 6)
            expected_value = round(expected_value or 0.0, 6)
        elif actual is False and expected_value is None:
            actual = None
        if actual != expected_value:
            return False, (field_name, actual, expected_value)
    return True, None


def create_or_verify(model_name, xml_name, natural_field, natural_value, values):
    model = env[model_name].sudo()
    external = env["ir.model.data"].sudo().search([
        ("module", "=", XMLID_MODULE), ("name", "=", xml_name),
    ], limit=1)
    if external:
        if external.model != model_name:
            raise RuntimeError(f"L’identifiant externe {xml_name} pointe vers {external.model}.")
        record = model.browse(external.res_id).exists()
        if not record:
            raise RuntimeError(f"L’identifiant externe {xml_name} pointe vers un enregistrement absent.")
        same, difference = values_equal(record, values)
        if not same:
            raise RuntimeError(f"Conflit avec l’enregistrement existant {xml_name}: {difference}.")
        return record, False

    collision = model.search([(natural_field, "=", natural_value)], limit=1)
    if collision:
        raise RuntimeError(
            f"Le code {natural_value!r} existe déjà dans {model_name} sans l’identifiant de migration attendu."
        )
    record = model.create(values)
    env["ir.model.data"].sudo().create({
        "module": XMLID_MODULE,
        "name": xml_name,
        "model": model_name,
        "res_id": record.id,
        "noupdate": True,
    })
    return record, True


def ext(kind, key):
    safe = "_".join(str(part).lower().replace("-", "_").replace(" ", "_") for part in key)
    return f"migration_{kind}_{safe}"


def run():
    if env.cr.dbname != DATABASE:
        raise RuntimeError(f"Base inattendue {env.cr.dbname!r}; seule {DATABASE!r} est autorisée.")
    required_models = set(EXPECTED)
    missing_models = required_models - set(env.registry.models)
    if missing_models:
        raise RuntimeError(f"Le module academic_records n’est pas installé: {sorted(missing_models)}")

    students_src = read_csv("Etudiants.csv")
    professors_src = read_csv("Professeurs.csv")
    modules_src = read_csv("Modules_Filieres.csv")
    schedules_src = read_csv("Horaires_Enseignement.csv")
    controls_src = read_csv("Calendrier_Controles.csv")
    exams_src = read_csv("Calendrier_Examens.csv")
    grades_src = read_csv("Notes.csv")
    if (len(students_src), len(professors_src), len(modules_src), len(schedules_src),
            len(controls_src), len(exams_src), len(grades_src)) != (36, 8, 12, 24, 12, 12, 216):
        raise RuntimeError("Les volumes de staging diffèrent du contrôle approuvé.")

    created = {model_name: 0 for model_name in EXPECTED}
    program_by_code = {}
    professor_by_code = {}
    module_by_code = {}
    student_by_code = {}

    try:
        programs_src = {}
        for row in modules_src:
            programs_src.setdefault(row["Code_Filiere"], row)
        for code, row in programs_src.items():
            values = {
                "code": code, "name": row["Nom_Filiere"],
                "source_file": "Modules_Filieres.xlsx", "source_row": source_row(row),
            }
            record, was_created = create_or_verify(
                "academic.program", ext("program", [code]), "code", code, values,
            )
            program_by_code[code] = record
            created["academic.program"] += int(was_created)

        for row in professors_src:
            code = row["ID_Professeur"]
            values = {
                "code": code,
                "name": f"{row['Prenom']} {row['Nom']}",
                "last_name": row["Nom"], "first_name": row["Prenom"],
                "email": optional(row["Email"]), "phone": optional(row["Telephone"]),
                "specialty": optional(row["Specialite"]),
                "modules_source": optional(row["Modules_Enseignes"]),
                "status_source": row["Statut"],
                "source_file": "Professeurs.xlsx", "source_row": source_row(row),
            }
            record, was_created = create_or_verify(
                "academic.professor", ext("professor", [code]), "code", code, values,
            )
            professor_by_code[code] = record
            created["academic.professor"] += int(was_created)

        for row in modules_src:
            code = row["Code_Module"]
            hours_tp = number(row["Heures_TP"])
            values = {
                "code": code, "name": row["Nom_Module"],
                "program_id": program_by_code[row["Code_Filiere"]].id,
                "academic_year": row["Annee_Academique"], "semester": row["Semestre"],
                "professor_id": professor_by_code[row["ID_Professeur"]].id,
                "hours_course": number(row["Heures_Cours"]),
                "hours_td": number(row["Heures_TD"]), "hours_tp": hours_tp,
                "hours_tp_available": row["Heures_TP"] not in (None, ""),
                "source_file": "Modules_Filieres.xlsx", "source_row": source_row(row),
            }
            record, was_created = create_or_verify(
                "academic.module", ext("module", [code]), "code", code, values,
            )
            module_by_code[code] = record
            created["academic.module"] += int(was_created)

        for row in students_src:
            code = row["Code_Etudiant"]
            values = {
                "code": code, "name": f"{row['Prenom']} {row['Nom']}",
                "last_name": row["Nom"], "first_name": row["Prenom"],
                "birth_date": date.fromisoformat(row["Date_Naissance"]) if row["Date_Naissance"] else False,
                "email": optional(row["Email"]), "phone": optional(row["Telephone"]),
                "program_id": program_by_code[row["Code_Filiere"]].id,
                "study_year": row["Annee_Etude"], "study_group": row["Groupe"],
                "status_source": row["Statut"],
                "source_file": "Etudiants.xlsx", "source_row": source_row(row),
            }
            record, was_created = create_or_verify(
                "academic.student", ext("student", [code]), "code", code, values,
            )
            student_by_code[code] = record
            created["academic.student"] += int(was_created)

        day_map = {
            "Lundi": "monday", "Mardi": "tuesday", "Mercredi": "wednesday",
            "Jeudi": "thursday", "Vendredi": "friday", "Samedi": "saturday",
            "Dimanche": "sunday",
        }
        type_map = {"Cours": "course", "TD": "td", "TP": "tp"}
        for row in schedules_src:
            code = row["ID_Seance"]
            values = {
                "code": code, "program_id": program_by_code[row["Code_Filiere"]].id,
                "module_id": module_by_code[row["Code_Module"]].id,
                "professor_id": professor_by_code[row["ID_Professeur"]].id,
                "day_of_week": day_map[row["Jour"]], "start_time": row["Heure_Debut"],
                "end_time": row["Heure_Fin"], "room": optional(row["Salle"]),
                "session_type": type_map[row["Type_Seance"]],
                "academic_year": row["Annee_Academique"], "semester": row["Semestre"],
                "source_file": "Horaires_Enseignement.xlsx", "source_row": source_row(row),
            }
            _, was_created = create_or_verify(
                "academic.schedule", ext("schedule", [code]), "code", code, values,
            )
            created["academic.schedule"] += int(was_created)

        assessments = [("Calendrier_Controles.csv", "Calendrier_Controles.xlsx", "control", "ID_Controle", "Date_Controle", controls_src),
                      ("Calendrier_Examens.csv", "Calendrier_Examens.xlsx", "exam", "ID_Examen", "Date_Examen", exams_src)]
        for _, source_name, kind, code_field, date_field, rows in assessments:
            for row in rows:
                code = row[code_field]
                values = {
                    "code": code, "assessment_type": kind,
                    "program_id": program_by_code[row["Code_Filiere"]].id,
                    "module_id": module_by_code[row["Code_Module"]].id,
                    "professor_id": professor_by_code[row["ID_Professeur_Cours"]].id,
                    "date": date.fromisoformat(row[date_field]),
                    "start_time": row["Heure_Debut"], "end_time": row["Heure_Fin"],
                    "room": optional(row["Salle"]),
                    "invigilator_id": professor_by_code[row["ID_Professeur_Surveillant"]].id
                        if row["ID_Professeur_Surveillant"] else False,
                    "academic_year": row["Annee_Academique"],
                    "source_file": source_name, "source_row": source_row(row),
                }
                _, was_created = create_or_verify(
                    "academic.assessment", ext("assessment", [code]), "code", code, values,
                )
                created["academic.assessment"] += int(was_created)

        for row in grades_src:
            key = [row["Code_Etudiant"], row["Code_Module"], row["Annee_Academique"], row["Semestre"]]
            legacy_key = "|".join(key)
            grades = {
                "control_grade": row["Note_Controle_sur_20"],
                "exam_grade": row["Note_Examen_sur_20"],
                "final_grade": row["Note_Finale_sur_20"],
            }
            values = {
                "legacy_key": legacy_key,
                "student_id": student_by_code[row["Code_Etudiant"]].id,
                "program_id": program_by_code[row["Code_Filiere"]].id,
                "module_id": module_by_code[row["Code_Module"]].id,
                "academic_year": row["Annee_Academique"], "semester": row["Semestre"],
                "control_grade": number(grades["control_grade"]),
                "control_grade_available": grades["control_grade"] not in (None, ""),
                "exam_grade": number(grades["exam_grade"]),
                "exam_grade_available": grades["exam_grade"] not in (None, ""),
                "final_grade": number(grades["final_grade"]),
                "final_grade_available": grades["final_grade"] not in (None, ""),
                "status_source": row["Statut"],
                "source_file": "Notes.xlsx", "source_row": source_row(row),
            }
            _, was_created = create_or_verify(
                "academic.grade", ext("grade", key), "legacy_key", legacy_key, values,
            )
            created["academic.grade"] += int(was_created)

        actual = {model: env[model].sudo().search_count([]) for model in EXPECTED}
        if actual != EXPECTED:
            raise RuntimeError(f"Les volumes Odoo ne correspondent pas au staging: {actual!r}")
        env.cr.commit()
    except Exception:
        env.cr.rollback()
        raise

    print("PHASE3_IMPORT_DATABASE", env.cr.dbname)
    print("PHASE3_CREATED_THIS_RUN", created)
    print("PHASE3_FINAL_MODEL_COUNTS", {model: env[model].sudo().search_count([]) for model in EXPECTED})
    print("PHASE3_TOTAL_IMPORTED", sum(EXPECTED.values()))


run()
