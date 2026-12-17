# ERP de gestion de la scolarité — ENSIASD Taroudant

## Présentation

Ce projet consiste à développer un système de gestion de la scolarité avec **Odoo 19**.

Il permet de centraliser les données académiques et de faciliter la gestion des étudiants, des professeurs, des modules, des emplois du temps et des évaluations.

Le projet intègre également un module d'intelligence artificielle permettant de générer des résumés de cours avec Google Gemini.

## Fonctionnalités

- Gestion des étudiants, professeurs, filières et modules.
- Gestion des emplois du temps et des évaluations.
- Importation et nettoyage des données scolaires.
- Intégration des applications Odoo : Contacts, Employés, Calendrier et eLearning.
- Dépôt des supports pédagogiques et génération de résumés avec Google Gemini.

## Technologies utilisées

- Odoo 19 Community
- Python
- PostgreSQL 17
- XML / CSV
- Google Gemini API
- Git / GitHub

## Structure du projet

- `addons/` : modules personnalisés Odoo.
- `data/` : fichiers Excel sources et données nettoyées.
- `migration/` : scripts de nettoyage et d'importation.
- `docs/` : documentation, guides et captures d'écran.
- `PROJECT_STATUS.md` : suivi de l'avancement.
- `TECHNICAL_ARCHITECTURE.md` : architecture technique.

## Modules développés

| Module | Description |
|---|---|
| `academic_records` | Gestion des données académiques. |
| `academic_ai` | Gestion des supports et résumés de cours avec Gemini. |
| `academic_integrations` | Liaison avec les applications standard d'Odoo. |

## État du projet

Les principales phases de préparation, de migration des données et de configuration d'Odoo ont été réalisées.

Les tests et la validation complète des accès professeur/étudiant, ainsi que la recette finale du module IA, restent à finaliser.

Les données utilisées dans ce projet sont fictives et destinées à des fins académiques.

## Équipe

- Yahia Bakziz
- Houssam ELBERROUHI
- Soufiane Mohtadi

---

**Projet académique — ENSIASD Taroudant**
