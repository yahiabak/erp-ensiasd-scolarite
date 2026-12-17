"""Create auditable Phase 3 staging CSVs from the untouched source workbooks."""

from __future__ import annotations

import csv
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path
import re

from openpyxl import load_workbook


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "source"
OUTPUT = ROOT / "data" / "cleaned"
LOG_FILE = OUTPUT / "phase3_anomalies.csv"

FILES = {
    "Etudiants.xlsx": ("Code_Etudiant",),
    "Professeurs.xlsx": ("ID_Professeur",),
    "Modules_Filieres.xlsx": ("Code_Module",),
    "Horaires_Enseignement.xlsx": ("ID_Seance",),
    "Calendrier_Controles.xlsx": ("ID_Controle",),
    "Calendrier_Examens.xlsx": ("ID_Examen",),
    "Notes.xlsx": ("Code_Etudiant", "Code_Module", "Annee_Academique", "Semestre"),
}
DATE_FIELDS = {"Date_Naissance", "Date_Controle", "Date_Examen"}
TIME_FIELDS = {"Heure_Debut", "Heure_Fin"}
FRENCH_MONTHS = {
    "janvier": 1, "février": 2, "mars": 3, "avril": 4, "mai": 5,
    "juin": 6, "juillet": 7, "août": 8, "septembre": 9,
    "octobre": 10, "novembre": 11, "décembre": 12,
}
LOG_HEADERS = [
    "Fichier_source", "Ligne_source", "Cle_enregistrement", "Champ",
    "Valeur_source", "Valeur_staging", "Traitement", "Statut",
]


def scalar(value):
    if value is None:
        return ""
    if isinstance(value, datetime):
        return value.date().isoformat()
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def parse_date(value):
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    text = str(value).strip()
    for fmt in ("%d/%m/%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            pass
    match = re.fullmatch(r"(\d{1,2})\s+([A-Za-zéû]+)\s+(\d{4})", text, re.I)
    if match:
        month = FRENCH_MONTHS.get(match.group(2).lower())
        if month:
            return date(int(match.group(3)), month, int(match.group(1)))
    raise ValueError(f"Date non reconnue: {text!r}")


def parse_time(value):
    text = str(value).strip().lower()
    match = re.fullmatch(r"(\d{1,2})\s*h\s*(\d{2})", text)
    if match:
        text = f"{int(match.group(1)):02d}:{match.group(2)}"
    if not re.fullmatch(r"(?:[01]?\d|2[0-3]):[0-5]\d", text):
        raise ValueError(f"Heure non reconnue: {value!r}")
    hour, minute = map(int, text.split(":"))
    return f"{hour:02d}:{minute:02d}"


def record_key(row, fields):
    return " | ".join(str(row[field]) for field in fields)


def load_rows(path):
    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        sheet = workbook.worksheets[0]
        iterator = sheet.iter_rows(values_only=True)
        headers = next(iterator)
        rows = []
        for excel_row, values in enumerate(iterator, start=2):
            record = dict(zip(headers, values))
            if not any(value is not None for value in record.values()):
                continue
            rows.append((excel_row, record))
        return list(headers), rows
    finally:
        workbook.close()


def write_csv(path, headers, rows):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=headers, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({header: scalar(row.get(header)) for header in headers})


def run():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    log = []
    cleaned = {}
    source_line_map = {}
    source_counts = {}

    for filename, key_fields in FILES.items():
        source_path = SOURCE / filename
        headers, source_rows = load_rows(source_path)
        source_counts[filename] = len(source_rows)
        by_key = defaultdict(list)
        for excel_row, row in source_rows:
            by_key[tuple(row.get(field) for field in key_fields)].append((excel_row, row))

        retained = []
        for key, occurrences in by_key.items():
            first_row, first = occurrences[0]
            for duplicate_row, duplicate in occurrences[1:]:
                if duplicate != first:
                    raise ValueError(
                        f"Doublon avec valeurs différentes dans {filename}, lignes "
                        f"{first_row} et {duplicate_row}, clé {key!r}; arbitrage requis."
                    )
                log.append({
                    "Fichier_source": filename,
                    "Ligne_source": duplicate_row,
                    "Cle_enregistrement": " | ".join(map(str, key)),
                    "Champ": "(ligne complète)",
                    "Valeur_source": f"copie exacte de la ligne {first_row}",
                    "Valeur_staging": "",
                    "Traitement": "Écarter une occurrence en double, conserver la première",
                    "Statut": "Corrigé automatiquement",
                })
            retained.append((first_row, dict(first)))

        output_rows = []
        for excel_row, row in retained:
            source_key = record_key(row, key_fields)
            row["Ligne_Source"] = excel_row
            for field in headers:
                value = row.get(field)
                if value in (None, ""):
                    continue
                if field in DATE_FIELDS:
                    normalized = parse_date(value)
                    if not isinstance(value, (datetime, date)):
                        log.append({
                            "Fichier_source": filename, "Ligne_source": excel_row,
                            "Cle_enregistrement": source_key, "Champ": field,
                            "Valeur_source": value, "Valeur_staging": normalized.isoformat(),
                            "Traitement": "Convertir la date textuelle en date ISO",
                            "Statut": "Corrigé automatiquement",
                        })
                    row[field] = normalized
                elif field in TIME_FIELDS:
                    normalized = parse_time(value)
                    if normalized != value:
                        log.append({
                            "Fichier_source": filename, "Ligne_source": excel_row,
                            "Cle_enregistrement": source_key, "Champ": field,
                            "Valeur_source": value, "Valeur_staging": normalized,
                            "Traitement": "Normaliser l’heure au format HH:MM",
                            "Statut": "Corrigé automatiquement",
                        })
                    row[field] = normalized

            if filename == "Notes.xlsx":
                grade_field = "Note_Examen_sur_20"
                grade = row.get(grade_field)
                if isinstance(grade, str) and grade.strip().upper() == "ABS":
                    row[grade_field] = None
                    log.append({
                        "Fichier_source": filename, "Ligne_source": excel_row,
                        "Cle_enregistrement": source_key, "Champ": grade_field,
                        "Valeur_source": grade, "Valeur_staging": "",
                        "Traitement": "Conserver la note vide; le statut indique l’absence à l’examen",
                        "Statut": "Normalisé sans imputation",
                    })
                elif isinstance(grade, str) and re.fullmatch(r"\d+,\d+", grade.strip()):
                    normalized = float(grade.replace(",", "."))
                    row[grade_field] = normalized
                    log.append({
                        "Fichier_source": filename, "Ligne_source": excel_row,
                        "Cle_enregistrement": source_key, "Champ": grade_field,
                        "Valeur_source": grade, "Valeur_staging": scalar(normalized),
                        "Traitement": "Convertir la virgule décimale en valeur numérique",
                        "Statut": "Corrigé automatiquement",
                    })
                for field in ("Note_Controle_sur_20", "Note_Examen_sur_20", "Note_Finale_sur_20"):
                    score = row.get(field)
                    if isinstance(score, (int, float)) and not 0 <= score <= 20:
                        raise ValueError(f"Note hors limites dans {filename} ligne {excel_row}: {field}={score}")

            output_rows.append(row)

        if len({tuple(row.get(field) for field in key_fields) for row in output_rows}) != len(output_rows):
            raise ValueError(f"Clé métier encore dupliquée après nettoyage: {filename}")
        cleaned[filename] = output_rows
        source_line_map[filename] = {
            tuple(row.get(field) for field in key_fields): excel_row
            for excel_row, row in retained
        }
        write_csv(OUTPUT / f"{Path(filename).stem}.csv", [*headers, "Ligne_Source"], output_rows)

    indexes = {
        Path(filename).stem: rows for filename, rows in cleaned.items()
    }
    students = {r["Code_Etudiant"] for r in indexes["Etudiants"]}
    professors = {r["ID_Professeur"] for r in indexes["Professeurs"]}
    modules = {r["Code_Module"]: r for r in indexes["Modules_Filieres"]}
    filieres = {r["Code_Filiere"] for r in indexes["Modules_Filieres"]}
    professors_by_id = {r["ID_Professeur"]: r for r in indexes["Professeurs"]}
    broken = []
    for module in modules.values():
        professor = professors_by_id.get(module["ID_Professeur"])
        taught = {code.strip() for code in (professor or {}).get("Modules_Enseignes", "").split(";")}
        if not professor or module["Code_Module"] not in taught:
            broken.append(("Modules_Filieres.xlsx", module["Code_Module"], "ID_Professeur/Modules_Enseignes", module["ID_Professeur"]))
    for professor in professors_by_id.values():
        for code in (professor.get("Modules_Enseignes") or "").split(";"):
            code = code.strip()
            if code and (code not in modules or modules[code]["ID_Professeur"] != professor["ID_Professeur"]):
                broken.append(("Professeurs.xlsx", professor["ID_Professeur"], "Modules_Enseignes", code))
    for filename in ("Horaires_Enseignement.xlsx", "Calendrier_Controles.xlsx", "Calendrier_Examens.xlsx"):
        for excel_row, row in load_rows(SOURCE / filename)[1]:
            if row.get("Code_Module") not in modules:
                broken.append((filename, excel_row, "Code_Module", row.get("Code_Module")))
            elif row.get("Code_Filiere") != modules[row["Code_Module"]]["Code_Filiere"]:
                broken.append((filename, excel_row, "Code_Filiere", row.get("Code_Filiere")))
            teacher = row.get("ID_Professeur", row.get("ID_Professeur_Cours"))
            if teacher and teacher not in professors:
                broken.append((filename, excel_row, "ID_Professeur", teacher))
            if teacher and teacher != modules[row["Code_Module"]]["ID_Professeur"]:
                broken.append((filename, excel_row, "Professeur/module", teacher))
    for row in indexes["Notes"]:
        if row["Code_Etudiant"] not in students or row["Code_Module"] not in modules:
            broken.append(("Notes.xlsx", record_key(row, FILES["Notes.xlsx"]), "Référence étudiant/module", "absente"))
        elif row["Code_Filiere"] != modules[row["Code_Module"]]["Code_Filiere"]:
            broken.append(("Notes.xlsx", record_key(row, FILES["Notes.xlsx"]), "Code_Filiere", row["Code_Filiere"]))
        elif row["Code_Filiere"] != next(s["Code_Filiere"] for s in indexes["Etudiants"] if s["Code_Etudiant"] == row["Code_Etudiant"]):
            broken.append(("Notes.xlsx", record_key(row, FILES["Notes.xlsx"]), "Filiere étudiant/module", row["Code_Filiere"]))
    for filename, rows in cleaned.items():
        if filename != "Notes.xlsx":
            continue
        for row in rows:
            for field in ("Note_Controle_sur_20", "Note_Examen_sur_20", "Note_Finale_sur_20"):
                value = row.get(field)
                if value not in (None, "") and not isinstance(value, (int, float)):
                    raise ValueError(f"Note non numérique après nettoyage: {record_key(row, FILES[filename])}, {field}={value!r}")
                if isinstance(value, (int, float)) and not 0 <= value <= 20:
                    raise ValueError(f"Note hors limites après nettoyage: {record_key(row, FILES[filename])}, {field}={value!r}")
    schedule = indexes["Horaires_Enseignement"]
    overlaps = []
    for index, left in enumerate(schedule):
        for right in schedule[index + 1:]:
            if any(left[field] != right[field] for field in ("Jour", "Annee_Academique", "Semestre")):
                continue
            left_start, left_end = (int(t[:2]) * 60 + int(t[3:]) for t in (left["Heure_Debut"], left["Heure_Fin"]))
            right_start, right_end = (int(t[:2]) * 60 + int(t[3:]) for t in (right["Heure_Debut"], right["Heure_Fin"]))
            if max(left_start, right_start) < min(left_end, right_end):
                for field in ("ID_Professeur", "Salle", "Code_Filiere"):
                    if left[field] == right[field]:
                        overlaps.append((left["ID_Seance"], right["ID_Seance"], field, left[field]))
    if overlaps:
        raise ValueError(f"Chevauchements d’horaires à arbitrer: {overlaps}")
    weighted_check = [
        row for row in indexes["Notes"]
        if all(isinstance(row.get(field), (int, float)) for field in (
            "Note_Controle_sur_20", "Note_Examen_sur_20", "Note_Finale_sur_20"
        ))
    ]
    weighted_mismatches = [
        row for row in weighted_check
        if round(0.4 * row["Note_Controle_sur_20"] + 0.6 * row["Note_Examen_sur_20"], 1) != row["Note_Finale_sur_20"]
    ]
    if weighted_mismatches:
        print("40/60 pattern exceptions:", len(weighted_mismatches))
    if broken:
        raise ValueError(f"Références non résolues: {broken[:20]}")

    missing_context = {
        "Etudiants.xlsx": ("Code_Etudiant",),
        "Professeurs.xlsx": ("ID_Professeur",),
        "Modules_Filieres.xlsx": ("Code_Module",),
        "Horaires_Enseignement.xlsx": ("ID_Seance",),
        "Calendrier_Controles.xlsx": ("ID_Controle",),
        "Calendrier_Examens.xlsx": ("ID_Examen",),
        "Notes.xlsx": FILES["Notes.xlsx"],
    }
    for filename, rows in cleaned.items():
        for row in rows:
            for field, value in row.items():
                if value not in (None, ""):
                    continue
                key_fields = missing_context[filename]
                status = "Valeur manquante à confirmer"
                if filename == "Notes.xlsx" and row.get("Statut") == "Absent à l’examen" and field in ("Note_Examen_sur_20", "Note_Finale_sur_20"):
                    status = "Absence connue; aucune note numérique imputée"
                    treatment = "Conserver vide; le statut indique l’absence à l’examen"
                else:
                    treatment = "Conserver vide; aucune valeur de remplacement n’est justifiée"
                log.append({
                    "Fichier_source": filename,
                    "Ligne_source": source_line_map[filename].get(tuple(row.get(k) for k in key_fields), ""),
                    "Cle_enregistrement": record_key(row, key_fields),
                    "Champ": field,
                    "Valeur_source": "",
                    "Valeur_staging": "",
                    "Traitement": treatment,
                    "Statut": status,
                })

    write_csv(LOG_FILE, LOG_HEADERS, log)
    print("Source rows:", source_counts)
    print("Staging rows:", {name: len(rows) for name, rows in cleaned.items()})
    print("Audit events:", len(log), "broken references:", len(broken))
    print("Schedule overlaps:", len(overlaps), "40/60 pattern matches:", len(weighted_check) - len(weighted_mismatches), "/", len(weighted_check))
    print("Output:", OUTPUT)


if __name__ == "__main__":
    run()
