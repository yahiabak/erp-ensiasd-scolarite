from odoo import fields, models


class AcademicSummary(models.Model):
    _name = "academic.summary"
    _description = "Historique des résumés de cours"
    _order = "create_date desc, id desc"

    name = fields.Char(string="Titre du cours", required=True, index=True)
    course_id = fields.Many2one("academic.course", string="Support source", required=True, ondelete="cascade", index=True)
    teacher_id = fields.Many2one("res.users", required=True, readonly=True, index=True)
    allowed_user_ids = fields.Many2many("res.users", "academic_summary_student_rel", "summary_id", "user_id", string="Étudiants autorisés", readonly=True)
    model_name = fields.Char(string="Modèle Gemini", readonly=True)
    content = fields.Html(string="Résumé", sanitize=True, readonly=True, required=True)
    state = fields.Selection([("done", "Terminé")], default="done", readonly=True, required=True)
