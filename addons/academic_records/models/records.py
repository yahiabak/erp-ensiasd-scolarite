import re

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


def _minutes(value):
    if not re.fullmatch(r"(?:[01]\d|2[0-3]):[0-5]\d", value or ""):
        raise ValidationError(_("L’heure doit respecter le format HH:MM."))
    hour, minute = (int(part) for part in value.split(":"))
    return hour * 60 + minute


class AcademicProgram(models.Model):
    _name = "academic.program"
    _description = "Filière académique"
    _rec_name = "name"
    _order = "code"

    code = fields.Char(required=True, index=True)
    name = fields.Char(required=True)
    source_file = fields.Char(required=True, readonly=True)
    source_row = fields.Integer(required=True, readonly=True)

    _code_unique = models.Constraint("UNIQUE(code)", "Le code de filière doit être unique.")


class AcademicProfessor(models.Model):
    _name = "academic.professor"
    _description = "Professeur académique"
    _rec_name = "name"
    _order = "code"

    code = fields.Char(required=True, index=True)
    name = fields.Char(required=True)
    last_name = fields.Char(required=True)
    first_name = fields.Char(required=True)
    email = fields.Char()
    phone = fields.Char()
    specialty = fields.Char()
    modules_source = fields.Char(string="Codes modules source")
    status_source = fields.Char(required=True)
    module_ids = fields.One2many("academic.module", "professor_id", string="Modules enseignés")
    source_file = fields.Char(required=True, readonly=True)
    source_row = fields.Integer(required=True, readonly=True)

    _code_unique = models.Constraint("UNIQUE(code)", "Le code professeur doit être unique.")


class AcademicStudent(models.Model):
    _name = "academic.student"
    _description = "Étudiant académique"
    _rec_name = "name"
    _order = "code"

    code = fields.Char(required=True, index=True)
    name = fields.Char(required=True)
    last_name = fields.Char(required=True)
    first_name = fields.Char(required=True)
    birth_date = fields.Date()
    email = fields.Char()
    phone = fields.Char()
    program_id = fields.Many2one("academic.program", required=True, ondelete="restrict", index=True)
    study_year = fields.Char(required=True)
    study_group = fields.Char(required=True)
    status_source = fields.Char(required=True)
    source_file = fields.Char(required=True, readonly=True)
    source_row = fields.Integer(required=True, readonly=True)

    _code_unique = models.Constraint("UNIQUE(code)", "Le code étudiant doit être unique.")


class AcademicModule(models.Model):
    _name = "academic.module"
    _description = "Module académique"
    _rec_name = "name"
    _order = "code"

    code = fields.Char(required=True, index=True)
    name = fields.Char(required=True)
    program_id = fields.Many2one("academic.program", required=True, ondelete="restrict", index=True)
    academic_year = fields.Char(required=True)
    semester = fields.Char(required=True)
    professor_id = fields.Many2one("academic.professor", required=True, ondelete="restrict", index=True)
    hours_course = fields.Float(required=True)
    hours_td = fields.Float(required=True)
    hours_tp = fields.Float()
    hours_tp_available = fields.Boolean(required=True, default=False)
    source_file = fields.Char(required=True, readonly=True)
    source_row = fields.Integer(required=True, readonly=True)

    _code_unique = models.Constraint("UNIQUE(code)", "Le code module doit être unique.")
    _hours_nonnegative = models.Constraint(
        "CHECK(hours_course >= 0 AND hours_td >= 0 AND hours_tp >= 0)",
        "Le volume horaire ne peut pas être négatif.",
    )


class AcademicSchedule(models.Model):
    _name = "academic.schedule"
    _description = "Séance d’enseignement"
    _rec_name = "code"
    _order = "academic_year, semester, day_of_week, start_time, code"

    code = fields.Char(required=True, index=True)
    program_id = fields.Many2one("academic.program", required=True, ondelete="restrict", index=True)
    module_id = fields.Many2one("academic.module", required=True, ondelete="restrict", index=True)
    professor_id = fields.Many2one("academic.professor", required=True, ondelete="restrict", index=True)
    day_of_week = fields.Selection([
        ("monday", "Lundi"), ("tuesday", "Mardi"), ("wednesday", "Mercredi"),
        ("thursday", "Jeudi"), ("friday", "Vendredi"), ("saturday", "Samedi"),
        ("sunday", "Dimanche"),
    ], required=True)
    start_time = fields.Char(required=True)
    end_time = fields.Char(required=True)
    room = fields.Char()
    session_type = fields.Selection([
        ("course", "Cours"), ("td", "TD"), ("tp", "TP"),
    ], required=True)
    academic_year = fields.Char(required=True)
    semester = fields.Char(required=True)
    source_file = fields.Char(required=True, readonly=True)
    source_row = fields.Integer(required=True, readonly=True)

    _code_unique = models.Constraint("UNIQUE(code)", "L’identifiant de séance doit être unique.")

    @api.constrains("module_id", "program_id", "professor_id", "start_time", "end_time")
    def _check_schedule(self):
        for record in self:
            if record.module_id.program_id != record.program_id:
                raise ValidationError(_("La filière de la séance doit correspondre à celle du module."))
            if record.module_id.professor_id != record.professor_id:
                raise ValidationError(_("Le professeur de la séance doit correspondre à celui du module."))
            if _minutes(record.end_time) <= _minutes(record.start_time):
                raise ValidationError(_("L’heure de fin doit être postérieure à l’heure de début."))


class AcademicAssessment(models.Model):
    _name = "academic.assessment"
    _description = "Contrôle ou examen"
    _rec_name = "code"
    _order = "date, start_time, code"

    code = fields.Char(required=True, index=True)
    assessment_type = fields.Selection([
        ("control", "Contrôle"), ("exam", "Examen"),
    ], required=True, index=True)
    program_id = fields.Many2one("academic.program", required=True, ondelete="restrict", index=True)
    module_id = fields.Many2one("academic.module", required=True, ondelete="restrict", index=True)
    professor_id = fields.Many2one("academic.professor", required=True, ondelete="restrict", index=True)
    date = fields.Date(required=True, index=True)
    start_time = fields.Char(required=True)
    end_time = fields.Char(required=True)
    room = fields.Char()
    invigilator_id = fields.Many2one("academic.professor", ondelete="restrict")
    academic_year = fields.Char(required=True)
    source_file = fields.Char(required=True, readonly=True)
    source_row = fields.Integer(required=True, readonly=True)

    _code_unique = models.Constraint("UNIQUE(code)", "L’identifiant de l’évaluation doit être unique.")

    @api.constrains("module_id", "program_id", "professor_id", "start_time", "end_time")
    def _check_assessment(self):
        for record in self:
            if record.module_id.program_id != record.program_id:
                raise ValidationError(_("La filière de l’évaluation doit correspondre à celle du module."))
            if record.module_id.professor_id != record.professor_id:
                raise ValidationError(_("Le professeur du module ne correspond pas à l’évaluation."))
            if _minutes(record.end_time) <= _minutes(record.start_time):
                raise ValidationError(_("L’heure de fin doit être postérieure à l’heure de début."))


class AcademicGrade(models.Model):
    _name = "academic.grade"
    _description = "Notes par étudiant et module"
    _rec_name = "legacy_key"
    _order = "academic_year, semester, student_id, module_id"

    legacy_key = fields.Char(required=True, index=True)
    student_id = fields.Many2one("academic.student", required=True, ondelete="restrict", index=True)
    program_id = fields.Many2one("academic.program", required=True, ondelete="restrict", index=True)
    module_id = fields.Many2one("academic.module", required=True, ondelete="restrict", index=True)
    academic_year = fields.Char(required=True)
    semester = fields.Char(required=True)
    control_grade = fields.Float()
    control_grade_available = fields.Boolean(required=True, default=False)
    exam_grade = fields.Float()
    exam_grade_available = fields.Boolean(required=True, default=False)
    final_grade = fields.Float()
    final_grade_available = fields.Boolean(required=True, default=False)
    status_source = fields.Char(required=True)
    source_file = fields.Char(required=True, readonly=True)
    source_row = fields.Integer(required=True, readonly=True)

    _legacy_key_unique = models.Constraint("UNIQUE(legacy_key)", "La clé historique de note doit être unique.")
    _student_module_unique = models.Constraint(
        "UNIQUE(student_id, module_id, academic_year, semester)",
        "Une seule ligne de notes est permise pour un étudiant et un module par semestre.",
    )
    _grades_in_range = models.Constraint(
        "CHECK(control_grade >= 0 AND control_grade <= 20 AND exam_grade >= 0 AND exam_grade <= 20 AND final_grade >= 0 AND final_grade <= 20)",
        "Les notes doivent être comprises entre 0 et 20.",
    )

    @api.constrains("student_id", "program_id", "module_id")
    def _check_grade_program(self):
        for record in self:
            if record.module_id.program_id != record.program_id or record.student_id.program_id != record.program_id:
                raise ValidationError(_("L’étudiant, la filière et le module doivent être cohérents."))
