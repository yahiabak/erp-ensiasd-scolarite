# Phase 3 — Mapping de migration

## Périmètre et état final

Les classeurs sources de `data/source/` restent inchangés. Le script `migration/phase3_clean.py` produit des CSV d’étape dans `data/cleaned/`, conserve les identifiants historiques et inscrit chaque dédoublonnage, normalisation ou donnée manquante dans `phase3_anomalies.csv`.

Les sept CSV sont des données nettoyées et contrôlées, importées via l’ORM Odoo dans les modèles dédiés `academic_records` sur `Ensiasd_ERP`. Les classeurs sources restent inchangés. Aucun compte utilisateur, employé, événement calendrier ou application standard n’a été créé/activé. Les professeurs et étudiants sont des enregistrements métier dédiés, sans identifiants Odoo.

## Sources et ordre de chargement envisagé

| Source | Clé historique | Destination Odoo | Dépendances / ordre |
|---|---|---|---|
| `Modules_Filieres.csv` | codes Filière et Module | `academic.program`, `academic.module` | Filières, professeurs, modules |
| `Professeurs.csv` | `ID_Professeur` | `academic.professor` | Référentiel avant les modules et événements |
| `Etudiants.csv` | `Code_Etudiant` | `academic.student` | Après les filières |
| `Horaires_Enseignement.csv` | `ID_Seance` | `academic.schedule` | Après Modules, Filières et Professeurs |
| `Calendrier_Controles.csv` | `ID_Controle` | `academic.assessment` (`assessment_type=control`) | Après Modules, Filières et Professeurs |
| `Calendrier_Examens.csv` | `ID_Examen` | `academic.assessment` (`assessment_type=exam`) | Après Modules, Filières et Professeurs |
| `Notes.csv` | Étudiant + Module + Année + Semestre | `academic.grade` | Après Étudiants, Modules et clés composites |

## Identifiants externes utilisés

Les codes du système source restent les identifiants de référence et sont associés à des identifiants externes stables sous `academic_records`, par exemple `migration_student_e001`, `migration_professor_p001`, `migration_module_gi101`, `migration_schedule_s001`, `migration_assessment_cc001` et des clés composées pour les notes. La seconde exécution a vérifié les valeurs existantes sans en créer de nouvelles.

## Modèle livré et décisions restantes

1. Les modèles `academic.program`, `.professor`, `.student`, `.module`, `.schedule`, `.assessment` et `.grade` sont livrés dans `addons/academic_records/`. Ils gardent les valeurs sources, les indicateurs de note disponible, et le fichier/numéro de ligne d’origine.
2. Contacts, Employés, Calendrier et eLearning ont été installés en Phase 4 et reliés par `academic_integrations`; aucun de ces modules standard n’a servi à réimporter les lignes Phase 3 elles-mêmes.
3. Confirmer la règle officielle de note finale. Les 214 lignes ayant trois notes numériques sont cohérentes avec 40 % contrôle / 60 % examen arrondis à un dixième, sans preuve d’une règle officielle. Aucune note finale n’a été recalculée.
4. Le traitement académique de l’absence à l’examen et des résultats incomplets doit être validé avant d’utiliser ces notes pour des décisions réelles.
5. Les champs manquants listés dans `data/cleaned/phase3_anomalies.csv` restent à compléter/valider humainement. Leur absence n’a pas empêché l’import fidèle des valeurs disponibles.

## Contrôle final

Import ORM dans `Ensiasd_ERP`: 2 filières, 8 professeurs, 36 étudiants, 12 modules, 24 séances, 12 contrôles + 12 examens, 216 notes (322 enregistrements au total en incluant les deux filières). Les volumes concordent avec le staging; ré-exécution: 0 création, valeurs vérifiées. Tests Odoo du module: 3 tests, 0 échec, 0 erreur. Phase 3 terminée; Phase 4 non commencée.
