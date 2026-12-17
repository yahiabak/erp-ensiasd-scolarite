{
    "name": "ENSIASD Academic Records",
    "version": "19.0.1.0.0",
    "category": "Education",
    "summary": "Données académiques migrées pour ENSIASD Taroudant",
    "author": "ENSIASD Taroudant",
    "license": "LGPL-3",
    "depends": ["base"],
    "data": [
        "security/ir.model.access.csv",
        "views/academic_records_views.xml",
        "views/academic_records_menus.xml",
    ],
    "application": True,
    "installable": True,
}
