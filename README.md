# ERP de gestion de la scolarité — ENSIASD Taroudant

## Présentation

ERP de gestion de la scolarité développé avec **Odoo 19 Community** pour centraliser et faciliter la gestion académique de l'ENSIASD Taroudant.

Le projet intègre également Google Gemini pour la génération automatique de résumés de cours.

## Fonctionnalités

- Gestion des étudiants, professeurs, filières et modules.
- Gestion des emplois du temps et évaluations.
- Importation et nettoyage des données scolaires.
- Intégration des applications Odoo : Contacts, Employés, Calendrier et eLearning.
- Gestion des supports pédagogiques et génération de résumés IA.

## Technologies

- Odoo 19 Community
- Python
- PostgreSQL 17
- XML / CSV
- Google Gemini API
- Git / GitHub

## Structure du projet

```text
├── addons/
├── data/
├── migration/
├── docs/
├── report/
├── requirements.txt
├── PROJECT_STATUS.md
├── TECHNICAL_ARCHITECTURE.md
└── README.md
```

## Installation

### Prérequis

- Python 3.x
- Odoo 19 Community
- PostgreSQL 17
- Git

### 1. Cloner le projet

```powershell
git clone https://github.com/USERNAME/REPOSITORY.git
cd REPOSITORY
```

### 2. Installer les dépendances

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 3. Configurer Odoo

Configurer `odoo.conf` avec les paramètres PostgreSQL et les chemins des addons Odoo et du projet.

### 4. Configurer Gemini

Définir la variable d'environnement `GEMINI_API_KEY` avec votre clé Google AI Studio.

### 5. Initialiser et démarrer

Depuis le dossier d'installation d'Odoo :

```powershell
python odoo-bin -c "PATH_TO_ODOO_CONF" -d academic_erp -i base --stop-after-init
python odoo-bin -c "PATH_TO_ODOO_CONF" -d academic_erp
```

Accès : http://localhost:8069

### 6. Installer les modules

Depuis Odoo, activer le mode développeur, actualiser la liste des applications et installer :

- `academic_records`
- `academic_integrations`
- `academic_ai`

## Documentation

- `TECHNICAL_ARCHITECTURE.md` : architecture technique.
- `PROJECT_STATUS.md` : état d'avancement.
- `docs/` : guides et captures d'écran.
- `report/` : rapport académique.

## État du projet

Les principales phases de développement, de migration et de configuration sont réalisées.

Les tests complets des accès professeur/étudiant et la validation finale du module IA restent à terminer.

## Équipe

- Yahia Bakziz
- Houssam ELBERROUHI
- Soufiane Mohtadi

---

**Projet académique — ENSIASD Taroudant - MGSI S3 | 2026–2027**
