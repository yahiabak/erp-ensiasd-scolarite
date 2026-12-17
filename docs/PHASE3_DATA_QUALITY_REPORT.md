# Phase 3 — Rapport de nettoyage des données

## Résultat du profilage

Les sept classeurs de `data/source/` ont été lus en mode lecture seule. Les données sont fictives pour l’année 2025-2026. Les fichiers sources n’ont pas été modifiés.

| Fichier | Lignes source | Lignes de staging | Notes |
|---|---:|---:|---|
| `Etudiants.xlsx` | 37 | 36 | Un doublon exact supprimé; deux valeurs de contact manquantes |
| `Professeurs.xlsx` | 9 | 8 | Un doublon exact supprimé; téléphone absent pour P006 |
| `Modules_Filieres.xlsx` | 12 | 12 | Heures de TP manquantes pour DS105 |
| `Horaires_Enseignement.xlsx` | 24 | 24 | Une heure textuelle normalisée; salle absente pour S006 |
| `Calendrier_Controles.xlsx` | 13 | 12 | Un doublon exact supprimé; deux champs manquants; une date textuelle normalisée |
| `Calendrier_Examens.xlsx` | 12 | 12 | Date textuelle normalisée; surveillant absent pour EX008 |
| `Notes.xlsx` | 217 | 216 | Un doublon exact supprimé; note en texte normalisée; absence conservée sans note numérique |
| **Total** | **324** | **320** | **4 occurrences dupliquées exactes retirées** |

## Corrections appliquées au staging

- E014 : date de naissance `15/03/2005` convertie en `2005-03-15`.
- CC007 : date `25/11/2025` convertie en `2025-11-25`.
- EX008 : date `14 janvier 2026` convertie en `2026-01-14`.
- S001 : heure `9h00` normalisée en `09:00`.
- E020 / DS101 : note d’examen `14,5` convertie en valeur numérique `14.5`.
- E022 / DS103 : la valeur `ABS` n’est pas une note; la cellule de note reste vide et le statut explicite « Absent à l’examen » est conservé. Aucune note zéro n’a été inventée.
- E012, P004, CC003 et E002 / GI101 : une occurrence a été retirée dans chaque cas après comparaison exacte de toutes les colonnes. Les valeurs conservées sont identiques aux doublons.

Les caractères français accentués ont été contrôlés dans les classeurs. Aucun caractère de remplacement Unicode U+FFFD n’a été détecté.

## Valeurs manquantes conservées

- E007 : téléphone.
- E019 : adresse e-mail.
- P006 : téléphone.
- DS105 : volume d’heures TP.
- S006 : salle.
- CC005 : salle.
- CC010 : professeur surveillant.
- EX008 : professeur surveillant.
- E023 / DS102 : note de contrôle et note finale.
- E022 / DS103 : note finale indisponible en raison de l’absence à l’examen; la politique de calcul doit être confirmée.

Ces champs restent vides dans les CSV. La ligne E023 / DS102 ne permet pas de calculer une note finale sans inventer une donnée. La note finale de l’étudiant absent ne sera pas assimilée à zéro sans règle validée.

## Contrôles de cohérence

- 36 codes étudiant, 8 codes professeur, 12 codes module, 24 identifiants de séance, 12 contrôles, 12 examens et 216 clés étudiant-module-semestre sont uniques après dédoublonnage.
- Aucune référence orpheline n’a été trouvée entre étudiants, filières, modules et professeurs; les codes de module déclarés par professeur concordent avec le référentiel des modules.
- Aucune incohérence filière-module ou professeur-module n’a été trouvée dans les séances, contrôles, examens et notes.
- Aucun chevauchement horaire n’a été détecté pour le même professeur, la même salle ou la même filière dans l’horaire d’enseignement fourni.
- Les 214 lignes ayant des notes de contrôle, d’examen et finale numériques concordent avec le motif 40 % / 60 % arrondi à un chiffre après la virgule. Le cahier des charges ne fixe pas cette pondération; les valeurs finales fournies ont donc été préservées et aucune valeur n’a été recalculée.
- Aucune ligne invalide n’a été rejetée; les quatre doublons exacts sont tracés dans le journal, et les données incomplètes restent signalées.

## Fichiers produits

`migration/phase3_clean.py` est le script reproductible. Il lit les classeurs sources sans écriture, normalise les champs déterministes et génère les sept CSV de `data/cleaned/` ainsi que `data/cleaned/phase3_anomalies.csv`.

## Résultat de la migration Odoo

Le module dédié `addons/academic_records/` a été installé dans `Ensiasd_ERP`. L’import a été réalisé avec l’ORM Odoo et limité à cette base. Les 320 lignes des sept CSV nettoyés donnent 322 enregistrements Odoo en comptant les deux filières de référence dérivées de `Modules_Filieres.csv` : 2 filières, 8 professeurs, 36 étudiants, 12 modules, 24 séances, 12 contrôles, 12 examens et 216 notes.

Chaque enregistrement conserve le nom du classeur source et son numéro de ligne. Des identifiants externes stables rendent l’import reprenable; une deuxième exécution a créé zéro enregistrement et a validé les valeurs et volumes présents. Vérification ORM finale : le module est installé et les comptes de chacun des sept modèles concordent avec les attentes. Le service Odoo et PostgreSQL étaient actifs et l’URL `http://localhost:8069/web/login?db=Ensiasd_ERP` a répondu HTTP 200.

Trois tests Odoo du module ont réussi : rejet des références programme incohérentes, distinction d’une note manquante d’un vrai zéro, et validation de la correspondance professeur-module pour un horaire. Résultat : 0 échec, 0 erreur.

Les champs manquants demeurent vides avec indicateurs de disponibilité; absence et note finale indisponible sont conservées distinctement. Aucune note finale n’a été recalculée. La règle 40/60 observée et la résolution académique des dossiers incomplets restent à valider avant usage décisionnel. Aucun utilisateur étudiant/professeur ni application standard n’a été créé/activé en Phase 3. Les bases PostgreSQL protégées n’ont pas été utilisées. Phase 3 terminée; Phase 4 non commencée.
