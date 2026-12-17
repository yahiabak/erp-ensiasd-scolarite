from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class AcademicStudent(models.Model):
    _inherit = "academic.student"

    partner_id = fields.Many2one(
        "res.partner", string="Contact Odoo", ondelete="restrict", index=True, copy=False, readonly=True,
    )


class AcademicProfessor(models.Model):
    _inherit = "academic.professor"

    partner_id = fields.Many2one(
        "res.partner", string="Contact Odoo", ondelete="restrict", index=True, copy=False, readonly=True,
    )
    employee_id = fields.Many2one(
        "hr.employee", string="Fiche employé", ondelete="restrict", index=True, copy=False, readonly=True,
    )

    @api.constrains("partner_id", "employee_id")
    def _check_employee_contact(self):
        for record in self:
            if record.employee_id and record.partner_id and record.employee_id.work_contact_id != record.partner_id:
                raise ValidationError(_("La fiche employé doit utiliser le contact associé au professeur."))


class AcademicModule(models.Model):
    _inherit = "academic.module"

    elearning_channel_id = fields.Many2one(
        "slide.channel", string="Cours eLearning", ondelete="restrict", index=True, copy=False, readonly=True,
    )

    @api.constrains("elearning_channel_id")
    def _check_elearning_channel_link(self):
        for record in self:
            if (record.elearning_channel_id and record.elearning_channel_id.academic_module_id
                    and record.elearning_channel_id.academic_module_id != record):
                raise ValidationError(_("Le cours eLearning doit pointer vers ce module ENSIASD."))


class AcademicAssessment(models.Model):
    _inherit = "academic.assessment"

    calendar_event_id = fields.Many2one(
        "calendar.event", string="Événement Calendrier", ondelete="restrict", index=True, copy=False, readonly=True,
    )

    @api.constrains("calendar_event_id")
    def _check_calendar_event_link(self):
        for record in self:
            if (record.calendar_event_id and record.calendar_event_id.academic_assessment_id
                    and record.calendar_event_id.academic_assessment_id != record):
                raise ValidationError(_("L’événement Calendrier doit pointer vers cette évaluation."))


class CalendarEvent(models.Model):
    _inherit = "calendar.event"

    academic_assessment_id = fields.Many2one(
        "academic.assessment", string="Contrôle / examen ENSIASD", ondelete="restrict", index=True, copy=False,
    )
    _academic_assessment_unique = models.Constraint(
        "UNIQUE(academic_assessment_id)", "Une évaluation ne peut avoir qu’un seul événement Calendrier."
    )

    @api.constrains("academic_assessment_id")
    def _check_assessment_link(self):
        for event in self:
            if (event.academic_assessment_id and event.academic_assessment_id.calendar_event_id
                    and event.academic_assessment_id.calendar_event_id != event):
                raise ValidationError(_("Le lien de l’évaluation doit pointer vers cet événement Calendrier."))


class SlideChannel(models.Model):
    _inherit = "slide.channel"

    academic_module_id = fields.Many2one(
        "academic.module", string="Module ENSIASD", ondelete="restrict", index=True, copy=False,
    )
    _academic_module_unique = models.Constraint(
        "UNIQUE(academic_module_id)", "Un module ENSIASD ne peut avoir qu’un seul cours eLearning."
    )

    @api.constrains("academic_module_id")
    def _check_academic_module_link(self):
        for channel in self:
            if (channel.academic_module_id and channel.academic_module_id.elearning_channel_id
                    and channel.academic_module_id.elearning_channel_id != channel):
                raise ValidationError(_("Le lien du module ENSIASD doit pointer vers ce cours eLearning."))
