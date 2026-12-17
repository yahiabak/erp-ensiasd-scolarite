{
    "name": "ENSIASD Academic AI",
    "version": "19.0.1.0.0",
    "category": "Education",
    "summary": "Supports de cours et résumés pédagogiques avec Google Gemini",
    "author": "ENSIASD Taroudant",
    "license": "LGPL-3",
    "depends": ["base", "web"],
    "data": [
        "security/academic_ai_security.xml",
        "security/ir.model.access.csv",
        "data/academic_ai_cron.xml",
        "views/academic_course_views.xml",
        "views/academic_summary_views.xml",
        "views/academic_menus.xml",
    ],
    "application": True,
    "installable": True,
}
