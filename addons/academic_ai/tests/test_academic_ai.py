import base64
from unittest.mock import patch

from odoo import Command
from odoo.exceptions import AccessError, UserError, ValidationError
from odoo.tests.common import TransactionCase, tagged

from ..models.course import extract_text, markdown_to_html
from ..models.gemini_client import split_text


@tagged("post_install", "-at_install")
class TestAcademicAI(TransactionCase):
    def test_txt_extraction_and_chunking(self):
        content = base64.b64encode("Cours réseau\nTCP/IP".encode("utf-8"))
        self.assertEqual(extract_text("cours.txt", content), "Cours réseau\nTCP/IP")
        chunks = split_text("a" * 70, limit=20)
        self.assertEqual("".join(chunks), "a" * 70)
        self.assertTrue(all(len(chunk) <= 20 for chunk in chunks))

    def test_reject_unsupported_file(self):
        with self.assertRaises(ValidationError):
            extract_text("cours.exe", base64.b64encode(b"not allowed"))

    def test_reject_empty_text(self):
        with self.assertRaises(ValidationError):
            course = self.env["academic.course"].create({
                "name": "Document vide",
                "filename": "cours.txt",
                "document": base64.b64encode(b"  \n "),
            })
            course.action_extract()

    def test_student_can_only_read_assigned_summaries(self):
        base_user = self.env.ref("base.group_user")
        teacher_group = self.env.ref("academic_ai.group_academic_teacher")
        student_group = self.env.ref("academic_ai.group_academic_student")
        teacher = self.env["res.users"].create({
            "name": "Professeur recette",
            "login": "academic-ai-teacher-test",
            "email": "teacher-test@example.invalid",
            "group_ids": [Command.set([base_user.id, teacher_group.id])],
        })
        other_teacher = self.env["res.users"].create({
            "name": "Autre professeur",
            "login": "academic-ai-other-teacher-test",
            "email": "other-teacher@example.invalid",
            "group_ids": [Command.set([base_user.id, teacher_group.id])],
        })
        allowed_student = self.env["res.users"].create({
            "name": "Étudiant autorisé",
            "login": "academic-ai-student-allowed-test",
            "email": "student-allowed@example.invalid",
            "group_ids": [Command.set([base_user.id, student_group.id])],
        })
        other_student = self.env["res.users"].create({
            "name": "Étudiant non autorisé",
            "login": "academic-ai-student-other-test",
            "email": "student-other@example.invalid",
            "group_ids": [Command.set([base_user.id, student_group.id])],
        })
        course = self.env["academic.course"].with_user(teacher).create({
            "name": "Cours de recette",
            "filename": "cours.txt",
            "document": base64.b64encode(b"Cours de test"),
            "student_ids": [Command.set([allowed_student.id])],
        })
        summary = self.env["academic.summary"].sudo().create({
            "name": course.name,
            "course_id": course.id,
            "teacher_id": teacher.id,
            "allowed_user_ids": [Command.set([allowed_student.id])],
            "content": "<p>Résumé de test</p>",
            "state": "done",
        })
        with self.assertRaises(UserError):
            course.with_user(teacher).write({"state": "processing"})
        with self.assertRaises(AccessError):
            course.with_user(allowed_student).action_generate_summary()
        self.assertIn(summary, self.env["academic.summary"].with_user(allowed_student).search([]))
        self.assertNotIn(summary, self.env["academic.summary"].with_user(other_student).search([]))
        with self.assertRaises(AccessError):
            summary.with_user(allowed_student).write({"name": "Modification interdite"})
        with self.assertRaises(AccessError):
            self.env["academic.course"].with_user(allowed_student).search([])
        self.assertFalse(self.env["academic.course"].with_user(other_teacher).search([("id", "=", course.id)]))
        with self.assertRaises(AccessError):
            course.with_user(other_teacher).write({"name": "Modification interdite"})
        self.env["academic.course"].with_user(self.env.ref("base.user_admin")).check_access("read")

    def test_reject_invalid_pdf(self):
        with self.assertRaises(ValidationError):
            extract_text("cours.pdf", base64.b64encode(b"not a PDF"))

    def test_markdown_is_rendered_as_safe_structured_html(self):
        rendered = markdown_to_html("## Définitions importantes\n\n- **TCP**: transport fiable.\n- UDP <non interprété>")
        self.assertIn("<h3>Définitions importantes</h3>", rendered)
        self.assertIn("<ul><li><strong>TCP</strong>: transport fiable.</li>", rendered)
        self.assertIn("&lt;non interprété&gt;", rendered)

    def test_generation_button_schedules_background_job(self):
        course = self.env["academic.course"].create({
            "name": "Résumé en arrière-plan",
            "filename": "cours.txt",
            "document": base64.b64encode(b"Support de test pour la mise en file."),
        })
        result = course.action_generate_summary()
        self.assertEqual(course.state, "processing")
        self.assertFalse(course.extracted_text)
        self.assertEqual(course.action_generate_summary()["params"]["type"], "warning")
        self.assertEqual(result["tag"], "display_notification")
        cron = self.env.ref("academic_ai.cron_process_pending_summaries")
        self.assertTrue(self.env["ir.cron.trigger"].sudo().search_count([("cron_id", "=", cron.id)]))

    def test_missing_key_marks_error_without_summary(self):
        course = self.env["academic.course"].create({
            "name": "Contrôle de configuration",
            "filename": "cours.txt",
            "document": base64.b64encode(b"Support de recette"),
        })
        if self.env["academic.course"].search_count([("state", "=", "processing")]):
            self.skipTest("Une demande réelle est déjà en attente.")
        course.action_generate_summary()
        with patch.dict("os.environ", GEMINI_API_KEY=""):
            job = self.env.ref("academic_ai.cron_process_pending_summaries")
            job.ir_actions_server_id.run()
        self.assertEqual(course.state, "error")
        self.assertIn("GEMINI_API_KEY", course.last_error)
        self.assertFalse(course.summary_ids)
