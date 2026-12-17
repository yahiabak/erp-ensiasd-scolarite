# Phase 4 — Paramétrage des applications Odoo

Date d’exécution : 2026-12-16. Base cible : `Ensiasd_ERP`. Les installations et créations de données décrites ici ont été limitées à cette base.

## Applications retenues

| Application | Module Odoo | Version observée | Usage ENSIASD |
|---|---|---:|---|
| Contacts | `contacts` | `19.0.1.0` | Répertoire de contacts rattaché aux étudiants et professeurs. |
| Employés | `hr` | `19.0.1.1` | Fiches de personnel des huit professeurs, avec contact professionnel associé. Aucune donnée contractuelle/salariale n’a été inventée. |
| Calendrier | `calendar` | `19.0.1.1` | Événements datés des contrôles et examens, avec horaire, salle, codes enseignant/surveillant et confidentialité interne. |
| eLearning | `website_slides` | `19.0.2.7` | Un espace de cours par module, rattaché au référentiel académique. |

Ce choix satisfait l’exigence d’au moins trois applications standard justifiées. `website_slides` installe ses dépendances Odoo pour site web et messagerie. Le module personnalisé `academic_integrations` ajoute les relations navigables entre modèles scolaires et applications standard; il dépend de `academic_records`, Contacts, Employés, Calendrier et eLearning.

## Configuration et volumes

- Contacts : 36 contacts étudiants et 8 contacts professeurs créés depuis les CSV propres, reliés aux dossiers académiques par clés étrangères et identifiants Odoo stables.
- Employés : 8 fiches de professeur reliées au même contact professionnel. Aucun compte utilisateur n’a été créé; le nombre de comptes Odoo est resté à un (administrateur).
- Calendrier : 24 événements, un par contrôle/examen. Les heures locales `Africa/Casablanca` sont converties en UTC pour Odoo. Les événements sont confidentiels et aucune personne n’a été invitée; aucun courriel n’a été envoyé.
- eLearning : 12 espaces de cours, un par module, avec filière, année et semestre dans leur description. Ils ont l’accès « membres », inscription « sur invitation » et restent non publiés sur le site.
- Contenus eLearning : 0 leçon/support ajouté. Aucun support pédagogique n’a été fourni pour alimenter les espaces pendant cette phase; les résumés existants du module IA n’ont pas été copiés ou publiés.
- Emploi du temps : les 24 séances hebdomadaires restent dans `academic.schedule`. Les classeurs ne fournissent pas les dates de début/fin des séries; aucune occurrence de calendrier artificielle n’a donc été créée.

## Module de liaison

`addons/academic_integrations/` ajoute et affiche ces relations :

- `academic.student.partner_id` vers Contacts;
- `academic.professor.partner_id` et `employee_id` vers Contacts et Employés;
- `academic.assessment.calendar_event_id` vers Calendrier, avec le lien inverse sur l’événement;
- `academic.module.elearning_channel_id` vers eLearning, avec le lien inverse sur le cours.

Les relations sont protégées contre les suppressions en cascade et vérifiées par des contraintes d’unicité/cohérence. Les ACL des dossiers académiques restent réservées aux administrateurs. Il n’y a encore aucun compte étudiant/professeur permettant de valider une connexion ou une consultation personnelle.

## Vérifications réalisées

- Odoo confirme les quatre modules standard à l’état `installed`; les versions sont listées ci-dessus.
- L’installation du module `academic_integrations` a terminé avec le code de sortie 0 et a chargé ses vues héritées.
- Un essai de création ORM des modèles Employé, Calendrier et eLearning a été fait dans un savepoint annulé; aucun enregistrement de test n’a été conservé.
- Import Phase 4 : 36 contacts étudiants, 8 contacts professeurs, 8 fiches Employés, 24 événements et 12 cours créés. Vérification des relations : 36/36, 8/8, 24/24 et 12/12.
- Réexécution du script : 0 création, mêmes liens et mêmes volumes. Les cours restent tous non publiés et membres seulement.
- Les services Windows Odoo/PostgreSQL sont `Running`; `http://localhost:8069/web/login?db=Ensiasd_ERP` répond HTTP 200. Le menu d’applications Odoo montre Contacts, Employees, Calendar et eLearning.
- Une sauvegarde de la base dédiée a été faite avant les installations : `C:\Users\YAHIYA BAKZIZ\AppData\Local\Temp\phase4_Ensiasd_ERP_20261216.dump`.

## À traiter dans les phases suivantes

- Ajouter et contrôler les supports/leçons réels aux 12 espaces; ne pas publier avant validation du contenu et des accès.
- Créer les comptes et groupes professeur/étudiant au moment de la phase d’accès/recette, puis contrôler séparément les permissions.
- Valider le traitement académique des absences et notes finales déjà signalées dans le rapport Phase 3.
- La Phase 5 (tests métier complets, recette multi-rôles et captures) n’a pas commencé.
