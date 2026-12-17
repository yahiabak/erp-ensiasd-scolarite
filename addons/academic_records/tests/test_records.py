from odoo.exceptions import ValidationError
from odoo.tests import TransactionCase


class TestAcademicRecords(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.program = cls.env["academic.program"].create({
            "code": "TEST-GI", "name": "Filière de test",
            "source_file": "test.xlsx", "source_row": 2,
        })
        cls.professor = cls.env["academic.professor"].create({
            "code": "TEST-P", "name": "Professeur test", "last_name": "Test",
            "first_name": "Professeur", "status_source": "Actif",
            "source_file": "test.xlsx", "source_row": 2,
        })
        cls.module = cls.env["academic.module"].create({
            "code": "TEST-M", "name": "Module test", "program_id": cls.program.id,
            "academic_year": "2025-2026", "semester": "S1",
            "professor_id": cls.professor.id, "hours_course": 1,
            "hours_td": 1, "hours_tp": 0, "hours_tp_available": True,
            "source_file": "test.xlsx", "source_row": 2,
        })

    def test_missing_grade_is_distinct_from_real_zero(self):
        student = self.env["academic.student"].create({
            "code": "TEST-E", "name": "Étudiant test", "last_name": "Test",
            "first_name": "Étudiant", "program_id": self.program.id,
            "study_year": "1A", "study_group": "1A-GI", "status_source": "Inscrit",
            "source_file": "test.xlsx", "source_row": 2,
        })
        grade = self.env["academic.grade"].create({
            "legacy_key": "TEST-E|TEST-M|2025-2026|S1",
            "student_id": student.id, "program_id": self.program.id,
            "module_id": self.module.id, "academic_year": "2025-2026", "semester": "S1",
            "control_grade": 0, "control_grade_available": True,
            "exam_grade": 0, "exam_grade_available": False,
            "final_grade": 0, "final_grade_available": False,
            "status_source": "Absent à l’examen", "source_file": "test.xlsx", "source_row": 2,
        })
        self.assertEqual(grade.control_grade, 0)
        self.assertTrue(grade.control_grade_available)
        self.assertFalse(grade.exam_grade_available)
        self.assertFalse(grade.final_grade_available)

    def test_grade_program_mismatch_is_rejected(self):
        other_program = self.env["academic.program"].create({
            "code": "TEST-DS", "name": "Autre filière",
            "source_file": "test.xlsx", "source_row": 3,
        })
        student = self.env["academic.student"].create({
            "code": "TEST-E2", "name": "Étudiant test 2", "last_name": "Test",
            "first_name": "Étudiant", "program_id": other_program.id,
            "study_year": "1A", "study_group": "1A-DS", "status_source": "Inscrit",
            "source_file": "test.xlsx", "source_row": 3,
        })
        with self.assertRaises(ValidationError):
            self.env["academic.grade"].create({
                "legacy_key": "TEST-E2|TEST-M|2025-2026|S1",
                "student_id": student.id, "program_id": other_program.id,
                "module_id": self.module.id, "academic_year": "2025-2026", "semester": "S1",
                "status_source": "Présent", "source_file": "test.xlsx", "source_row": 3,
            })

    def test_schedule_requires_matching_module_professor(self):
        other_professor = self.env["academic.professor"].create({
            "code": "TEST-P2", "name": "Autre professeur", "last_name": "Autre",
            "first_name": "Professeur", "status_source": "Actif",
            "source_file": "test.xlsx", "source_row": 3,
        })
        with self.assertRaises(ValidationError):
            self.env["academic.schedule"].create({
                "code": "TEST-S", "program_id": self.program.id, "module_id": self.module.id,
                "professor_id": other_professor.id, "day_of_week": "monday",
                "start_time": "09:00", "end_time": "10:00", "session_type": "course",
                "academic_year": "2025-2026", "semester": "S1",
                "source_file": "test.xlsx", "source_row": 2,
            })

