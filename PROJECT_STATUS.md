# État du projet — ERP ENSIASD Taroudant

Dernière mise à jour — 17 décembre 2026

## Recette du 17 décembre 2026 — poste Windows actuel

**Génération Gemini et lecture multi-utilisateurs validées sur un cours.** Les résultats ci-dessous remplacent les réserves multi-utilisateurs du 16 décembre. Le rapport historique reste inchangé.

- La base du poste précédent était absente. Après autorisation, création de `Ensiasd_ERP` sur PostgreSQL 16.14 avec Odoo 19.0-20261116. Instance du projet sur http://127.0.0.1:8079. Aucun changement demandé à `ensiasdTP4` ni à la configuration du service 8069.
- Installation des modules du dépôt et de leurs dépendances. Les scripts existants des phases 3 et 4 ont importé 322 enregistrements (2 filières, 36 étudiants, 8 professeurs, 12 modules, 24 horaires, 24 évaluations, 216 notes) et créé leurs liens, dont 12 espaces eLearning privés. Le contrôle initial de phase 4 exige des cours non publiés. Ne pas le réutiliser tel quel après la publication de recette.
- Ajout du tableau de bord administrateur. Le graphique et la vue pivot sont accessibles, total contrôlé de 36 étudiants. Quatre sessions Edge distinctes avec l’administrateur et trois nouveaux comptes internes. Refus de lecture des dossiers scolaires au professeur et aux deux étudiants. Refus des supports et de la génération aux étudiants.
- Publication réservée aux membres de GI101, GI102 et GI106. Trois articles consultés par le compte inscrit. L’autre étudiant voit zéro leçon et le lien TCP/UDP le redirige sans le contenu. Les neuf autres espaces restent non publiés.
- Tests Odoo `--test-tags=/academic_ai,/academic_records` après mise à jour des deux modules. Dernier résultat à 19 h 16, 11 tests, 0 échec, 0 erreur. Le scénario de droits utilise une donnée temporaire de test, sans appel Gemini. La capture 10 montre le résultat et les noms des tests importés du véritable journal local `%LOCALAPPDATA%\EnsiasdValidation\run.log` dans `ir.logging`.
- Le service 8069 prenait la tâche IA sans connaître `academic.course`. Le déclenchement local après validation de la transaction évite cette attente. La cause du blocage sur le poste précédent reste indéterminée.
- Le 17 décembre à 19 h 27, le clic professeur a répondu en 174 ms. La tâche Odoo a duré 2,41 s. Après un HTTP 503 puis un délai dépassé avec Gemini 3.8 Flash, la génération a réussi avec `gemini-3.1-flash-lite`, disponible dans le catalogue authentifié. Le client distingue désormais les délais, les interruptions de connexion et les réponses invalides.
- PostgreSQL confirme le résumé n° 5 du support « Réseaux informatiques — TCP/IP ». L’étudiante inscrite a lu le même contenu après rechargement. Écriture refusée, liste vide et lecture directe refusée pour le compte hors groupe. Les éléments IPv4, /24, TCP, UDP, DNS, routeur et commutateur sont conformes au fichier fictif. Deux notes conservent leurs astérisques. Cette recette ne mesure pas la qualité sur plusieurs cours.
- [Traitement](docs/screenshots/final_validation/07_demande_gemini_en_file.png), [historique](docs/screenshots/final_validation/07c_historique_professeur.png), [résumé intégral](docs/screenshots/final_validation/08e_resume_integral_professeur.png), [lecture étudiante](docs/screenshots/final_validation/08f_resume_integral_etudiante.png), [compte hors groupe](docs/screenshots/final_validation/08d_etudiant_non_autorise.png). La capture 07b conserve le HTTP 503 antérieur. Les 11 tests automatisés précèdent la dernière modification du client, vérifiée par la recette réelle. Voir le [guide](docs/PHASE2_TEST_GUIDE.md).

## Historique du poste précédent — 16 décembre 2026

### Résumé

La Phase 0 est terminée. Odoo Server `19.0-20261130` et PostgreSQL 17.10 fonctionnent localement. La base PostgreSQL `Ensiasd_ERP` a été créée après vérification de son absence, puis initialisée par Odoo 19 avec le module `base` et ses dépendances techniques. La page de connexion HTTP Odoo répond avec cette base sélectionnée. À la fin de la Phase 0, aucune application fonctionnelle supplémentaire n'était installée.

La Phase 1 est terminée. Les sept classeurs Excel fictifs sont enregistrés dans `data/source/`. Ils couvrent 36 étudiants distincts, 8 professeurs, 12 modules et 2 filières, avec des anomalies intentionnelles de doublons, valeurs manquantes et formats hétérogènes. Les identifiants et relations entre classeurs ont été vérifiés.

La Phase 2 reste en attente de recette utilisateur : le module `academic_ai` est installé sur `Ensiasd_ERP`, un résumé Gemini réel est enregistré et l'essai visuel du bouton a précédemment affiché « Loading » sans nouveau résumé visible. Les Phases 3 et 4 sont terminées. La Phase 5 a fait l'objet de tests ciblés et d'une capture d'administration; la recette multi-rôles reste ouverte. Le rapport Phase 6 a été refondu en français et livré en DOCX/PDF (17 pages, limite de 25 respectée), avec structure alignée sur les sept étapes du cahier des charges, une capture réelle, une répartition des responsabilités, des réserves de recette et des liens officiels Gemini. GitHub reste reporté à la séance conjointe demandée par l'utilisateur.

## Avancement par phase

| Phase | Responsable(s) | Statut | Résultat / reste à faire |
|---|---|---|---|
| Phase 0 — Inspection et préparation de l'environnement | Tous | Terminé | Services, configuration, PostgreSQL, inventaire des bases, création autorisée de `Ensiasd_ERP`, initialisation Odoo et accès HTTP vérifiés. |
| Phase 1 — Sept fichiers Excel sources | Houssam ELBERROUHI | Terminé | Sept classeurs créés dans `data/source/`, contrôles de volumes et relations effectués. |
| Phase 2 — Module personnalisé de résumé IA | soufiane mohtadi | En attente de recette utilisateur | `academic_ai` est installé; 7 tests Odoo passent et une génération Gemini réelle est déjà sauvegardée. Le dernier clic depuis l'interface est resté sur « Loading » sans nouvelle ligne d'historique visible. La recette des comptes professeur/étudiant reste à valider. |
| Phase 3 — Nettoyage et migration | Yahia Bakziz | Terminé | 320 lignes de staging importées comme 322 enregistrements ORM (2 filières de référence + 320 lignes); volumes, ré-exécution sans doublons et 3 tests Odoo vérifiés. Données manquantes préservées; notes finales non recalculées. |
| Phase 4A — Configuration Odoo | Yahia Bakziz | Terminé | Contacts, Employés, Calendrier installés et reliés aux dossiers académiques; quatre applications standard retenues au total avec eLearning. |
| Phase 4B — eLearning | soufiane mohtadi | Terminé | 12 cours (un par module) créés en accès membres/sur invitation, non publiés; aucun compte étudiant ni leçon n'a été créé. |
| Phase 5 — Tests et captures | Tous | Réalisée avec réserves | 9 tests ciblés rapportés, 0 échec/erreur dans le lot excluant le test de création des utilisateurs; suite complète : 1 erreur liée à `notification_type` obligatoire. Capture d'administration réelle jointe; recette professeur/étudiant encore ouverte. |
| Phase 6 — Rédaction du rapport | Houssam ELBERROUHI (rédaction), tous (validation) | Rapport rédigé; relecture collective à faire | Rapport académique refondu en PDF 17 pages (≤25) et DOCX dans `report/`; capture réelle disponible intégrée, répartition attribuée documentée, liens Gemini cliquables et réserves de recette explicites. Les autres captures métier ne sont pas disponibles. |
| Phase 6 — GitHub | Tous | Différée sur demande | Aucun dépôt créé ni lien publié; étape à réaliser avec l'utilisateur lors d'une séance ultérieure. |

## Phase 0 — éléments vérifiés

### Installation et services

- Service Windows `odoo-server-19.0` : `RUNNING` (vérifié par `sc.exe query`).
- Service Windows `postgresql-x64-17` : `RUNNING` (vérifié par `sc.exe query`).
- Installation : `C:\Program Files\Odoo 19.0.20261130`.
- Commande de version via l'interpréteur embarqué : `Odoo Server 19.0-20261130`.
- Exécutable : `C:\Program Files\Odoo 19.0.20261130\server\odoo-bin`.
- Configuration active : `C:\Program Files\Odoo 19.0.20261130\server\odoo.conf`.
- Interpréteur Python embarqué : Python 3.12.3 (Python système détecté séparément précédemment : 3.11.9).
- Module `web_enterprise` absent des chemins d'addons configurés/actifs inspectés. L'édition disponible est Community au niveau des addons fournis; aucune vérification de contrat/licence commercial n'a été effectuée.
- Addons configurés/runtimes : `C:\Program Files\Odoo 19.0.20261130\server\odoo\addons`, `C:\Program Files\Odoo 19.0.20261130\server\addons`, et `C:\Users\YAHIYA BAKZIZ\AppData\Local\OpenERP S.A\Odoo\addons\19.0`. Le premier chemin contient 702 dossiers d'addons.
- PostgreSQL `17.10 on x86_64-windows`; service actif et port `localhost:5432` accessible.
- L'instance répond sur `127.0.0.1:8069`.

### Configuration PostgreSQL et état des bases

- La configuration active d'Odoo utilise `localhost`, port `5432`, rôle `openpg`; le secret reste dans le fichier local et n'est pas reproduit ici.
- Le rôle `openpg` est autorisé à créer des bases (`rolcreatedb=true`).
- Avant création, une interrogation PostgreSQL a confirmé que `Ensiasd_ERP` n'existait pas.
- `Ensiasd_ERP` est créée avec propriétaire `openpg`, encodage UTF-8 et `template0`.
- La création n'a pas modifié les bases existantes : `TP5`, `ormvao_database`, `ormvao_database_gptversion`, `ormvao_database_test`, `ormvao_database_test1`, `ormvao_dbb`, `ormvao_dss`, `ormvao_test`, `ormvao_v2`, `postgres`.
- La liste antérieure des bases et la vérification des registres Odoo restent consignées dans l'historique de cette inspection; seule `TP5` était une base Odoo parmi elles. Elle n'a pas été utilisée comme cible.

### Initialisation de `Ensiasd_ERP`

- Initialisation Odoo terminée avec code de sortie 0; les journaux montrent le chargement de `base` et d'un registre opérationnel.
- Module `base` : version `19.0.1.3`.
- Modules en statut installé dans la nouvelle base (14) : `api_doc`, `auth_passkey`, `auth_totp`, `base`, `base_import`, `base_import_module`, `base_setup`, `bus`, `html_editor`, `iap`, `rpc`, `web`, `web_tour`, `web_unsplash`.
- Ces modules sont le socle Odoo et ses dépendances techniques. Aucune application métier comme Contacts, Employés, Calendrier ou eLearning n'a été installée dans `Ensiasd_ERP`.
- 146 modèles sont enregistrés dans `ir_model` après initialisation.
- La commande d'initialisation a affiché un avertissement car la syntaxe `--without-demo=all` n'est plus valide en Odoo 19; Odoo a indiqué utiliser `True` comme valeur booléenne de repli. L'initialisation a réussi. L'option de démo n'a pas été revérifiée séparément dans la base.
- L'exécution CLI n'a pas pu créer le répertoire de journalisation configuré sous Program Files et a basculé sur la sortie standard; ce message était non bloquant. Le service Odoo existant est resté actif et la page web répond.

### Accès HTTP et navigateur

- `Invoke-WebRequest http://localhost:8069/web/login?db=Ensiasd_ERP` retourne HTTP 200.
- Dans le navigateur, la page de connexion Odoo s'affiche et le champ Base contient `Ensiasd_ERP`.
- Ce contrôle confirme l'accessibilité de la page de connexion pour cette base; aucune authentification utilisateur n'a été effectuée.
- La configuration Odoo n'a pas été modifiée; la configuration actuelle expose le sélecteur de base et accepte le paramètre `db`.

### Applications standard installables détectées

Scan des manifests Odoo (`installable=True` et `application=True`) dans les chemins actifs; 34 applications détectées. Ce sont des applications disponibles sur disque, pas des applications installées dans `Ensiasd_ERP`.

`account`, `calendar`, `contacts`, `crm`, `data_recycle`, `fleet`, `hr`, `hr_attendance`, `hr_expense`, `hr_holidays`, `hr_recruitment`, `hr_skills`, `im_livechat`, `lunch`, `mail`, `maintenance`, `marketing_card`, `mass_mailing`, `mass_mailing_sms`, `mrp`, `point_of_sale`, `pos_restaurant`, `project`, `project_todo`, `purchase`, `repair`, `sale_management`, `stock`, `survey`, `website`, `website_event`, `website_hr_recruitment`, `website_sale`, `website_slides`.

### Dossier du projet

Inventaire récursif après inspection :

- `AGENTS.md` — instructions permanentes; vérifié et mis à jour.
- `PROJECT_STATUS.md` — état, résultats, phases et reste à faire; mis à jour.
- `Projets.pdf` — 452 460 octets, 2 pages; cahier des charges lu.
- `TECHNICAL_ARCHITECTURE.md` — architecture et environnement; vérifié et mis à jour.

Aucun autre fichier ni sous-dossier n'a été listé. La commande `git status` a été essayée lors de la rédaction Phase 6, mais le dossier de projet courant ne contient pas de dépôt Git (`fatal: not a git repository`). Aucun dépôt GitHub n'a été créé.

## Éléments restant à vérifier plus tard

- Le contenu des 12 espaces eLearning, les comptes étudiants/professeurs et le contrôle de leurs accès restent à préparer/recetter; les espaces sont actuellement non publiés.
- La règle officielle des notes finales et le traitement des absences restent à confirmer; les valeurs n'ont pas été recalculées.
- Les groupes et règles d'accès professeur/étudiant restent à définir et tester dans les phases suivantes; en Phase 3, les ACL des nouveaux modèles sont réservées aux administrateurs Odoo.
- Les valeurs sources manquantes (coordonnées, salle/surveillant, heures TP, notes) restent à compléter ou arbitrer. La règle de note finale et le statut académique des absences restent à confirmer; aucun résultat final n'a été recalculé.
- La recette visuelle avec des comptes professeur et étudiant, ainsi que le test automatisé multi-rôle, restent à terminer; la suite complète rencontre actuellement une contrainte du schéma de création de `res.users`.
- L'état Git reste inconnu, car Git n'est pas disponible dans le PATH.

## Fichiers de référence

- `AGENTS.md` — instructions permanentes, environnement confirmé, garde-fous et responsabilités.
- `PROJECT_STATUS.md` — suivi des phases et constats confirmés.
- `TECHNICAL_ARCHITECTURE.md` — architecture cible et décisions restant à prendre.

## Phase 1 — livrables et contrôles

| Classeur | Enregistrements (doublons inclus) | Contenu |
|---|---:|---|
| `data/source/Etudiants.xlsx` | 37 | 36 étudiants distincts, deux filières, données de contact et de scolarité. |
| `data/source/Professeurs.xlsx` | 9 | 8 professeurs distincts et codes des modules enseignés. |
| `data/source/Modules_Filieres.xlsx` | 12 | 12 modules répartis entre GI et DSIA, avec rattachements aux enseignants. |
| `data/source/Horaires_Enseignement.xlsx` | 24 | Deux séances hebdomadaires par module : cours et TD/TP. |
| `data/source/Calendrier_Controles.xlsx` | 13 | 12 contrôles planifiés et un doublon. |
| `data/source/Calendrier_Examens.xlsx` | 12 | 12 examens planifiés. |
| `data/source/Notes.xlsx` | 217 | 216 couples étudiant-module distincts et un doublon. |

Les classeurs sont fictifs et couvrent l'année académique 2025-2026. Les feuilles contiennent des tableaux Excel filtrables, dont les en-têtes sont sur la première ligne pour faciliter l'import ultérieur.

Anomalies préparées pour le nettoyage en Phase 3 : doublon étudiant `E012`; téléphone étudiant absent pour `E007`; courriel absent pour `E019`; date de naissance de `E014` saisie en texte; doublon professeur `P004`; téléphone de `P006` absent; volume TP de `DS105` manquant; heure `9h00` au lieu du format `HH:MM` dans la séance `S001`; salle manquante pour `S006`; doublon de contrôle `CC003`; date textuelle pour `CC007`; salle manquante pour `CC005`; surveillant manquant pour `CC010`; date textuelle « 14 janvier 2026 » et surveillant manquant pour `EX008`; note de contrôle manquante pour `E023` / `DS102`; note d'examen stockée comme texte `14,5` pour `E020` / `DS101`; absence d'examen codée `ABS` pour `E022` / `DS103`; doublon de note `E002` / `GI101`.

Contrôles effectués après export : les sept fichiers s'ouvrent avec un tableau et les en-têtes attendus; comptes distincts 36 étudiants, 8 professeurs, 12 modules et 2 filières; 216 clés étudiant-module distinctes dans les notes; chaque module possède deux séances hebdomadaires; aucune référence brisée ni chevauchement d'horaire par enseignant, filière ou salle n'a été détecté.

Convention de données à valider par l'école : les notes finales fictives ont été produites comme moyenne pondérée à 40 % contrôle et 60 % examen lorsque les deux notes sont disponibles. Cette pondération est une hypothèse de fabrication des données de démonstration, pas une règle officielle confirmée. Les dates de calendrier et pondérations devront être approuvées avant toute migration réelle.

## Plan de suite

1. Faire valider par l'utilisateur la recette visuelle Phase 2 déjà documentée, avec les rôles professeur et étudiant.
2. Corriger la fixture multi-rôle, relancer la suite complète et compléter les captures de parcours métier après mise à disposition des comptes.
3. Faire relire et valider collectivement le rapport Phase 6, puis préparer le dépôt GitHub avec l'utilisateur; aucun dépôt n'est encore publié.

## Phase 2 — recette en attente de validation utilisateur (2026-12-16)

- L'utilisateur a autorisé le développement complet du module IA `academic_ai` avec Google Gemini et les tests réels, sur la seule base `Ensiasd_ERP`.
- Module préparé dans `addons/academic_ai/`: modèles de support et d'historique, extraction PDF/DOCX/TXT, découpage du texte, appel REST réel Gemini, contrôles de taille/format, groupes et règles professeur/étudiant/administrateur, vues et menus.
- Aucun package supplémentaire n'est requis par le module: l'interpréteur Odoo dispose de Python 3.12.3, `requests` et PyPDF2; l'appel API utilise les bibliothèques standard de Python. `python-docx` et `google.genai` ne sont pas présents et ne sont pas nécessaires à cette implémentation.
- Modèle utilisé par défaut: `gemini-3.8-flash`, configurable par `GEMINI_MODEL`. Documentation Google consultée: palier gratuit et palier payant, tarifs et quotas variables selon date et projet.
- Clé: après confirmation explicite de l'utilisateur, elle a été saisie dans un prompt PowerShell masqué et définie comme variable d'environnement Machine. Le module l'envoie en en-tête HTTP; elle n'est pas dans le dépôt, les journaux, le code ni l'URL.
- Contrôles effectués: syntaxe Python compilée et XML bien formé; 6 tests Odoo passent après chargement réel du module.
- Après que l'utilisateur a demandé une nouvelle tentative en mode admin, la vérification effective du contexte montrait encore `IsAdministrator=False`; le recours à une commande élevée a toutefois permis de contrôler les services et de joindre Odoo/PostgreSQL.
- Services vérifiés par CIM: `odoo-server-19.0` et `postgresql-x64-17` sont `Running`. Le service Odoo s'exécute en `LocalSystem`; PostgreSQL en `NetworkService`. HTTP `http://127.0.0.1:8069/web/login?db=Ensiasd_ERP` retourne HTTP 200.
- L'installation initiale a détecté une incompatibilité Odoo 19 (`res.groups.category_id` absent). Le module a été corrigé pour utiliser `res.groups.privilege` et les groupes utilisateurs Odoo 19 (`group_ids`).
- `academic_ai` est installé/mis à jour dans la seule base `Ensiasd_ERP`; contrôle Odoo en lecture seule: état `installed`, version `19.0.1.0.0`, modèles `academic.course` et `academic.summary` enregistrés.
- Configuration active: chemin du dépôt ajouté à `addons_path`; le service `odoo-server-19.0` redémarré. Services Odoo et PostgreSQL `Running`; connexion web `/web/login?db=Ensiasd_ERP` HTTP 200.
- La variable Machine `GEMINI_API_KEY` a été vérifiée présente sans lire ni afficher sa valeur. Le modèle Odoo a effectué un appel réel: une première réponse HTTP 503 temporaire, puis une génération réussie lors de la reprise. Le résumé est sauvegardé par ORM dans PostgreSQL: support de recette ID 4, résumé ID 3, modèle `gemini-3.8-flash`, contenu HTML d'environ 3 479 caractères. Les sept sections exigées ont été vérifiées; le rendu Markdown a été converti en HTML sûr.
- Tests Odoo ciblés réellement exécutés: 6 tests, 0 échec, 0 erreur. Ils couvrent extraction TXT et découpage, fichier vide, PDF invalide, extension rejetée, rendu Markdown sûr, permissions d'étudiant autorisé/non autorisé, absence d'accès étudiant aux supports, cloisonnement entre professeurs et accès administrateur.
- Le rapport de l'API et l'enregistrement sont confirmés en contexte Odoo CLI/ORM avec la configuration active. La recette visuelle avec une session authentifiée professeur/étudiant reste à exécuter par l'utilisateur; elle est détaillée dans `docs/PHASE2_TEST_GUIDE.md` et utilise le résumé déjà généré afin d'éviter un nouvel appel Gemini obligatoire.
- Bases préexistantes et phases ultérieures non touchées à cette étape. La Phase 3 a ensuite été explicitement ouverte par l'utilisateur.

## Phase 3 — nettoyage, mapping et migration (2026-12-16)

- L'utilisateur a explicitement demandé de commencer la Phase 3. La Phase 2 reste en attente de recette utilisateur; aucune Phase 4 ou ultérieure n'est commencée.
- `Projets.pdf` confirme sept classeurs fictifs avec bruit de données, puis demande nettoyage, mapping, import et contrôle qualité des lignes corrigées/rejetées.
- Inspection de sept sources en lecture seule : 324 lignes initiales; identifiants étudiants, professeurs, modules, horaires, contrôles, examens et notes profilés.
- Script reproductible `migration/phase3_clean.py` créé. Il conserve les sources, retire seulement quatre lignes dont le doublon est exactement identique, normalise trois dates, une heure et la note textuelle `14,5`; il convertit `ABS` en note vide tout en conservant le statut explicite d'absence.
- Sept CSV de staging créés sous `data/cleaned/`: 320 lignes retenues au total. Le journal `data/cleaned/phase3_anomalies.csv` contient les doublons, normalisations et données manquantes. Aucun enregistrement invalide n'a été rejeté; aucune valeur manquante n'a été inventée.
- Contrôles sur les données nettoyées : 36 étudiants, 8 professeurs, 12 modules, 24 séances, 12 contrôles, 12 examens et 216 clés étudiant-module-semestre; aucune référence cassée, aucun décalage filière/professeur-module et aucun chevauchement horaire détecté.
- 214 lignes complètes concordent avec le motif observé 40 % contrôle / 60 % examen arrondi au dixième. Cette pondération n'est pas spécifiée comme règle officielle dans le cahier des charges; les notes finales existantes n'ont pas été recalculées.
- Modèle de destination dédié livré dans `addons/academic_records/` : filières, professeurs, étudiants, modules, horaires, évaluations et notes. Les ACL sont réservées au groupe administrateur Odoo; aucun utilisateur/compte étudiant ou professeur n'a été créé. Aucun module standard n'a été activé pour cette phase.
- Le module `academic_records` est installé dans `Ensiasd_ERP` (Odoo `19.0-20261130`). Import ORM réalisé et vérifié : 2 filières, 8 professeurs, 36 étudiants, 12 modules, 24 séances, 12 contrôles, 12 examens et 216 notes, soit 322 enregistrements. Les 320 lignes conservées des sources sont traçables par fichier et ligne d'origine.
- Contrôle de reprise : une seconde exécution de l'importeur a créé 0 doublon, vérifié les valeurs et retrouvé les mêmes volumes. Identifiants externes stables utilisés; toute cible différente de `Ensiasd_ERP` est refusée. Une sauvegarde PostgreSQL de cette base a été prise avant les écritures.
- Tests du module : 3 tests Odoo, 0 échec et 0 erreur. Vérification finale en lecture seule : module installé, modèles présents aux volumes attendus, services Odoo/PostgreSQL `Running`, URL de connexion `http://localhost:8069/web/login?db=Ensiasd_ERP` répond HTTP 200. Aucun autre module ou base n'a été visé.
- Les valeurs manquantes et le statut d'absence restent explicites; aucune note finale n'a été recalculée selon la pondération 40/60 non confirmée. Les données manquantes demandant arbitrage humain restent dans le journal qualité, sans empêcher l'import fidèle des valeurs disponibles.
- `docs/PHASE3_DATA_QUALITY_REPORT.md` et `migration/PHASE3_MAPPING.md` documentent les volumes, les modèles finaux, les preuves de migration et les limites. Les bases préexistantes protégées n'ont pas été touchées. À la clôture de la Phase 3, la Phase 4 n'avait pas encore commencé; voir les travaux ci-dessous. La Phase 2 reste en attente de recette utilisateur.

## Phase 4 — paramétrage Odoo et eLearning (2026-12-16)

- `Projets.pdf` demande au moins trois applications Odoo utilisées et justifiées; quatre ont été retenues : Contacts (`contacts`), Employés (`hr`), Calendrier (`calendar`) et eLearning (`website_slides`). Les quatre sont vérifiées `installed` dans `Ensiasd_ERP`.
- `addons/academic_integrations/` relie les modèles scolaires aux applications standard et affiche les relations dans les vues. Le module est installé et ses vues ont été chargées par Odoo.
- 44 contacts, 8 fiches Employé reliées aux professeurs, 24 événements de contrôle/examen et 12 espaces eLearning liés aux modules ont été configurés. Réexécution de l’importeur : 0 création, mêmes liens et volumes.
- Les événements Calendrier sont confidentiels; aucune invitation ni notification email n'a été envoyée. Les cours sont membres seulement, sur invitation et non publiés. Ils ne contiennent pas encore de leçon; aucun compte étudiant/professeur supplémentaire n'a été créé (un compte Odoo existant, administrateur).
- Les séances hebdomadaires restent dans `academic.schedule`, car les sources ne précisent pas la période de récurrence nécessaire à leur création comme événements datés. Le Calendrier contient les contrôles/examens dont la date est fournie.
- Vérifications : essai ORM dans un savepoint annulé, états/versions des applications, relations et accès eLearning, réexécution idempotente, services Odoo/PostgreSQL actifs et URL de connexion HTTP 200. Le menu Odoo expose Contacts, Employees, Calendar et eLearning.
- Rapport détaillé : `docs/PHASE4_STANDARD_APPS.md`. À la clôture de la Phase 4, la Phase 5 n'avait pas commencé; la recette utilisateur de Phase 2 restait indépendante et en attente.

## Phase 5 — tests et captures (2026-12-16)

- Vérifications en lecture seule avant test : services Windows `odoo-server-19.0` et `postgresql-x64-17` `Running`; ports 8069 et 5432 accessibles; `http://localhost:8069/web/login?db=Ensiasd_ERP` retourne HTTP 200.
- Sauvegarde effectuée avant le lot de tests : `C:\Users\YAHIYA BAKZIZ\AppData\Local\Temp\phase56_Ensiasd_ERP_20261216.dump`. Seule la base `Ensiasd_ERP` a été ciblée.
- Suite ciblée Odoo : 9 tests rapportés, 0 échec et 0 erreur lorsque le test de permissions qui crée plusieurs utilisateurs est exclu. Couverture sélectionnée : extraction/découpage TXT, fichier vide, formats/PDF invalides, rendu HTML sûr, mise en file, validations académiques et contraintes de cohérence.
- Suite complète : 1 erreur dans `TestAcademicAI.test_student_can_only_read_assigned_summaries`, lors de la création d'un `res.users` temporaire; le schéma impose `notification_type` NOT NULL et le registre du test ne permet pas de renseigner ce champ. Aucun compte permanent n'a été créé. Le défaut est ouvert et la permission multi-rôle n'est pas déclarée validée.
- Journaux : `logs/phase5_odoo_tests.log` (suite complète en erreur) et `logs/phase5_odoo_tests_scoped.log` (sélection réussie). Le champ de journalisation configuré sous Program Files n'étant pas accessible au processus CLI, Odoo a écrit sur stdout; `Tee-Object` a conservé la sortie dans le dépôt.
- Capture réelle de la page Applications Odoo, session administrateur : `docs/screenshots/01_applications_odoo.png`. Aucune capture professeur/étudiant n'a été faite; aucun compte de ces rôles n'existe.
- Une ancienne erreur et les essais intermédiaires sont conservés dans les journaux de recette; seuls le lot final ciblé et son périmètre sont retenus comme réussite partielle.

## Phase 6 — rédaction du rapport (2026-12-16)

- Le rapport a été réorganisé selon le cahier des charges : introduction, analyse, conception, paramétrage Odoo, module IA, migration, tests/recette et déploiement/conduite du changement, puis répartition, conclusion et références.
- Livrables : `report/Rapport_Projet_ERP_ENSIASD.docx` et `report/Rapport_Projet_ERP_ENSIASD.pdf`; sources de génération : `report/generate_report.py` et `report/render_pdf.py`.
- Le PDF final comporte 17 pages, sous le maximum de 25. Il a été rasterisé et inspecté visuellement; aucun saut blanc n'a été relevé. Une capture réelle de l'écran Applications Odoo en session administrateur est intégrée et légendée. C'est la seule capture pertinente disponible dans le dossier; aucune vue professeur/étudiant, import ou résumé Web n'a été fabriquée.
- Trois liens vers la documentation officielle Google Gemini sont cliquables dans le PDF. Version, quota et prix sont présentés comme dépendants du modèle, du palier et de la date.
- Le tableau d'équipe reprend les responsabilités assignées dans `AGENTS.md`; il ne présente pas ces rôles comme un relevé d'heures ou une validation collective.
- La rédaction est livrée; la relecture de l'équipe, la recette professeur/étudiant et l'évaluation IA sur plusieurs cours restent ouvertes. La génération réelle documentée porte sur un seul cours fictif.
- GitHub reporté sur demande : aucun dépôt créé, aucune publication ni URL inventée. L'étape GitHub attend la séance de travail conjointe.


