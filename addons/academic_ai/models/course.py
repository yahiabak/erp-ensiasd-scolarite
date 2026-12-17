import base64
import re
import io
import zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from html import escape
from xml.etree import ElementTree

from odoo import SUPERUSER_ID, api, fields, models, _
from odoo.orm.registry import Registry
from odoo.exceptions import UserError, ValidationError

from .gemini_client import generate_summary


MAX_FILE_BYTES = 15 * 1024 * 1024
_summary_worker = ThreadPoolExecutor(max_workers=1, thread_name_prefix="academic-summary")


def _run_pending_job(dbname):
    # Never reuse a request cursor or pass a recordset between threads.
    with Registry(dbname).cursor() as cr:
        env = api.Environment(cr, SUPERUSER_ID, {})
        if env["academic.course"].search_count([("state", "=", "processing")], limit=1):
            job = env.ref("academic_ai.cron_process_pending_summaries")
            if job.active:
                try:
                    job.method_direct_trigger()
                except UserError:
                    # Another scheduler owns the cron lock. Its periodic run remains active.
                    return



def markdown_to_html(text):
    """Render the small Markdown subset used by Gemini without trusting HTML."""
    output = []
    list_kind = None

    def close_list():
        nonlocal list_kind
        if list_kind:
            output.append("</{}>".format(list_kind))
            list_kind = None

    def inline(value):
        escaped = str(escape(value))
        return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escaped)

    for raw_line in (text or "").splitlines():
        line = raw_line.strip()
        heading = re.match(r"^(#{1,6})\s+(.+)$", line)
        item = re.match(r"^(?:[-*]\s+|\d+[.)]\s+)(.+)$", line)
        if not line or line == "---":
            close_list()
            if line == "---":
                output.append("<hr/>")
            continue
        if heading:
            close_list()
            level = min(len(heading.group(1)) + 1, 6)
            output.append("<h{}>{}</h{}>".format(level, inline(heading.group(2)), level))
        elif item:
            kind = "ol" if re.match(r"^\d", line) else "ul"
            if list_kind != kind:
                close_list()
                output.append("<{}>".format(kind))
                list_kind = kind
            output.append("<li>{}</li>".format(inline(item.group(1))))
        else:
            close_list()
            output.append("<p>{}</p>".format(inline(line)))
    close_list()
    return "".join(output)


def extract_text(filename, content):
    extension = (filename or "").rsplit(".", 1)[-1].lower()
    raw = base64.b64decode(content or b"")
    if extension == "txt":
        for encoding in ("utf-8-sig", "utf-8", "cp1252"):
            try:
                return raw.decode(encoding).strip()
            except UnicodeDecodeError:
                continue
        raise ValidationError(_("Le fichier TXT n'utilise pas un encodage reconnu."))
    if extension == "pdf":
        try:
            from PyPDF2 import PdfReader
            reader = PdfReader(io.BytesIO(raw), strict=True)
            if reader.is_encrypted:
                raise ValidationError(_("Les PDF protégés par mot de passe ne sont pas acceptés."))
            return "\n".join(page.extract_text() or "" for page in reader.pages).strip()
        except ValidationError:
            raise
        except Exception as error:
            raise ValidationError(_("Impossible de lire le PDF: %s", str(error)[:180]))
    if extension == "docx":
        try:
            with zipfile.ZipFile(io.BytesIO(raw)) as docx:
                document = ElementTree.fromstring(docx.read("word/document.xml"))
            namespace = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
            return "\n".join("".join(node.itertext()) for node in document.findall(".//w:p", namespace)).strip()
        except Exception as error:
            raise ValidationError(_("Impossible de lire le DOCX: %s", str(error)[:180]))
    raise ValidationError(_("Formats acceptés : PDF, DOCX et TXT."))


class AcademicCourse(models.Model):
    _name = "academic.course"
    _description = "Support de cours académique"
    _order = "write_date desc, id desc"

    name = fields.Char(string="Titre du cours", required=True)
    teacher_id = fields.Many2one("res.users", string="Professeur", required=True, default=lambda self: self.env.user, index=True)
    filename = fields.Char(string="Nom du fichier", required=True)
    document = fields.Binary(string="Support de cours", required=True, attachment=False)
    extracted_text = fields.Text(string="Texte extrait", readonly=True, copy=False)
    state = fields.Selection([("draft", "Brouillon"), ("processing", "En cours"), ("ready", "Prêt"), ("error", "Erreur")], default="draft", required=True)
    summary_ids = fields.One2many("academic.summary", "course_id", string="Historique des résumés")
    last_error = fields.Char(readonly=True, copy=False)

    @api.constrains("filename", "document")
    def _check_document(self):
        for record in self:
            if record.filename and record.filename.rsplit(".", 1)[-1].lower() not in ("pdf", "docx", "txt"):
                raise ValidationError(_("Formats acceptés : PDF, DOCX et TXT."))
            if record.document:
                if len(record.document) > ((MAX_FILE_BYTES + 2) // 3) * 4:
                    raise ValidationError(_("Le fichier ne peut pas dépasser 15 Mo."))
                data = base64.b64decode(record.document)
                if len(data) > MAX_FILE_BYTES:
                    raise ValidationError(_("Le fichier ne peut pas dépasser 15 Mo."))
                if not data:
                    raise ValidationError(_("Le fichier est vide."))

    def _extract(self, *, queued=False):
        for record in self:
            text = extract_text(record.filename, record.document)
            if not text:
                raise ValidationError(_("Aucun texte n'a été extrait. Le PDF est peut-être scanné ou vide."))
            if len(text) > 900_000:
                raise ValidationError(_("Le texte extrait dépasse la limite autorisée."))
            super(AcademicCourse, record).write({"extracted_text": text, "state": "processing" if queued else "ready", "last_error": False})

    def action_extract(self):
        self.check_access("write")
        if any(record.state == "processing" for record in self):
            raise UserError(_("Génération déjà en cours."))
        self._extract()
        return True

    def action_generate_summary(self):
        self.ensure_one()
        self.check_access("write")
        if self.state == "processing":
            return {
                "type": "ir.actions.client",
                "tag": "display_notification",
                "params": {"title": _("Génération en cours"), "message": _("La demande est déjà en traitement."), "type": "warning"},
            }
        cron = self.env.ref("academic_ai.cron_process_pending_summaries").sudo()
        if not cron.active:
            raise UserError(_("Le traitement automatique des résumés est désactivé."))
        super().write({"state": "processing", "last_error": False})
        # Keep a persistent fallback if this process stops before dispatch.
        cron._trigger(at=self.env.cr.now() + timedelta(minutes=1))
        dbname = self.env.cr.dbname
        self.env.cr.postcommit.add(lambda: _summary_worker.submit(_run_pending_job, dbname))
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": _("Demande enregistrée"),
                "message": _("Traitement en arrière-plan. Actualisez la fiche pour consulter l’historique."),
                "type": "info",
                "next": {"type": "ir.actions.client", "tag": "soft_reload"},
            },
        }

    def action_refresh_summary(self):
        self.ensure_one()
        self.check_access("read")
        return {"type": "ir.actions.client", "tag": "soft_reload"}

    @api.model
    def _cron_process_pending_summaries(self):
        course = self.sudo().search([("state", "=", "processing")], order="write_date, id", limit=1)
        if not course:
            return
        try:
            with self.env.cr.savepoint():
                if not course.extracted_text:
                    course._extract(queued=True)
                text, model = generate_summary(course.extracted_text)
                if not text:
                    raise UserError(_("Gemini a renvoyé un résumé vide."))
                self.env["academic.summary"].sudo().create({
                    "name": course.name,
                    "course_id": course.id,
                    "teacher_id": course.teacher_id.id,
                    "allowed_user_ids": [(6, 0, course.student_ids.ids)],
                    "model_name": model,
                    "content": markdown_to_html(text),
                    "state": "done",
                })
                course.write({"state": "ready", "last_error": False})
        except UserError as error:
            course.write({"state": "error", "last_error": str(error)[:250]})
        except Exception:
            course.write({"state": "error", "last_error": _("Erreur interne pendant la génération ou l’enregistrement.")})

    student_ids = fields.Many2many("res.users", "academic_course_student_rel", "course_id", "user_id", string="Étudiants autorisés", domain=[("share", "=", False)])

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if self.env.user.has_group("academic_ai.group_academic_admin"):
                vals.setdefault("teacher_id", self.env.uid)
            else:
                for field in ("state", "last_error", "extracted_text", "summary_ids"):
                    vals.pop(field, None)
                vals["teacher_id"] = self.env.uid
        return super().create(vals_list)

    def _check_generated_fields(self, vals):
        if {"extracted_text", "state", "last_error", "summary_ids"}.intersection(vals):
            raise UserError(_("Les champs de génération sont gérés par Odoo."))

    def write(self, vals):
        if not self.env.su and not self.env.user.has_group("academic_ai.group_academic_admin"):
            self._check_generated_fields(vals)
            if "teacher_id" in vals and vals["teacher_id"] != self.env.uid:
                raise UserError(_("Vous ne pouvez pas transférer la responsabilité du support."))
            if any(record.teacher_id.id != self.env.uid for record in self):
                raise UserError(_("Vous ne pouvez modifier que vos propres supports."))
        result = super().write(vals)
        if "student_ids" in vals:
            for record in self:
                record.summary_ids.sudo().write({"allowed_user_ids": [(6, 0, record.student_ids.ids)]})
        if {"filename", "document"}.intersection(vals):
            super().write({"extracted_text": False, "state": "draft", "last_error": False})
        return result

