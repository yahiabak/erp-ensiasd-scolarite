# Architecture technique — ERP ENSIASD Taroudant

## Instance de recette du 17 décembre 2026

Odoo 19.0-20261116 et PostgreSQL 16.14 sur le poste actuel. Base `Ensiasd_ERP` créée avec autorisation. Le processus local écoute sur `127.0.0.1:8079` et charge les modules du dépôt. Le lanceur, les données Odoo et les secrets de connexion chiffrés par DPAPI restent dans `%LOCALAPPDATA%\EnsiasdValidation`. Ce processus est à relancer après redémarrage. Voir le [guide de test](docs/PHASE2_TEST_GUIDE.md).

- Le service 8069 partage le serveur PostgreSQL mais ignore le chemin des modules et utilise un autre répertoire de données. Ne pas accéder à cette base par 8069. Pour un déploiement permanent, isoler les bases desservies ou harmoniser les chemins et le stockage de tous les processus.
- Le clic contrôle le droit d’écriture et enregistre la demande. Après validation de la transaction, un exécuteur limité à un traitement par processus ouvre un curseur indépendant et lance la tâche Odoo sous son verrou natif. La tâche périodique reste disponible en secours. Un processus sans le modèle reporte le déclenchement. Le délai de reprise dépend donc de la disponibilité du processus équipé.
- L’extraction et l’appel externe sont hors requête Web. Un point de sauvegarde protège la création du résumé. Une erreur annule cette création et renseigne la fiche. Le formulaire se recharge au clic, puis **Actualiser le traitement** relit le résultat. Il n’y a pas de suivi automatique continu.
- Les champs techniques de génération sont protégés contre la modification directe par le professeur. Les règles limitent les supports au propriétaire et les résumés aux lecteurs attribués. Les groupes restent des utilisateurs internes Odoo avec les droits standard associés. Le tableau de bord repose sur les mêmes droits que les dossiers scolaires. Les leçons utilisent les inscriptions eLearning indépendamment des lecteurs des résumés.
- Onze tests réussis. Le test de droits s’exécute après chargement des modules et laisse Odoo renseigner les préférences de notification. Les sessions Web sont vérifiées. La génération réelle puis la lecture du résumé n° 5 sont validées avec `gemini-3.1-flash-lite` sur le port 8079. Cette sélection appartient à la session. Le modèle par défaut reste `gemini-3.8-flash`, qui a renvoyé HTTP 503 puis dépassé le délai de lecture. La clé saisie en mode masqué est transmise uniquement en mémoire au processus dédié.

## Environnement historique du 16 décembre 2026

- Odoo Server `19.0-20261130`; édition disponible identifiée comme Community par les addons fournis : aucun module `web_enterprise` dans les chemins d'addons actifs. La licence/édition contractuelle n'a pas fait l'objet d'une vérification commerciale.
- Service Odoo `odoo-server-19.0` et service PostgreSQL `postgresql-x64-17` actifs.
- Python embarqué par Odoo : 3.12.3.
- PostgreSQL 17.10, joignable sur `localhost:5432`, rôle `openpg`.
- Configuration Odoo : `C:\Program Files\Odoo 19.0.20261130\server\odoo.conf`.
- Odoo répond sur `http://localhost:8069`; `/web/login?db=Ensiasd_ERP` retourne HTTP 200 et la page affiche cette base sélectionnée.
- Base créée : `Ensiasd_ERP`, propriétaire `openpg`, UTF-8. `base` est en version `19.0.1.3`; 14 modules de socle/dépendances sont installés et 146 modèles sont enregistrés.
- Aucune application fonctionnelle n'a été installée dans cette base. 34 applications installables sont présentes sur disque; liste complète dans `PROJECT_STATUS.md`.
- Une base Odoo antérieure `TP5` existe, mais elle n'est pas la cible du projet. Les autres bases existantes sont protégées et ne doivent pas être modifiées pour ce projet.

## Cible fonctionnelle

Centraliser les données scolaires actuellement réparties dans sept classeurs, gérer étudiants, professeurs, filières, modules, emplois du temps, contrôles, examens et notes, puis proposer aux étudiants les résumés de cours générés par un véritable modèle d'IA dans Odoo.

## Phase 2 — composants et historique

- Addon Odoo: `addons/academic_ai`, dépendances `base` et `web`; aucun addon métier standard supplémentaire n'est installé par cette phase.
- Modèle `academic.course`: support PDF/DOCX/TXT, propriétaire professeur, liste explicite d'étudiants autorisés, extraction et statut.
- Modèle `academic.summary`: versions immuables de résumés générés, lien au support et liste des lecteurs autorisés; stockage via ORM Odoo/PostgreSQL.
- Fournisseur: Google Gemini Developer API via `generateContent`, avec modèle par défaut `gemini-3.8-flash`, configurable dans `GEMINI_MODEL`. L'appel utilise la clé d'environnement `GEMINI_API_KEY` dans un en-tête HTTP, sans clé dans l'URL ou le dépôt.
- Extraction: PyPDF2 déjà présent pour PDF; bibliothèques standard `zipfile` et `xml.etree` pour DOCX; décodage UTF-8/CP1252 pour TXT. Taille fichier maximum 15 Mio; extraction maximum 900 000 caractères; blocs de 30 000 caractères, avec synthèse finale pour un document découpé. Les PDF image nécessitant OCR ne sont pas pris en charge.
- Résilience: délai réseau de 105 secondes maximum par opération, budget de 110 secondes vérifié avant chaque tentative, deux reprises possibles sur HTTP 429 et certaines erreurs HTTP 5xx, aucune reprise automatique sur expiration du délai; sortie bornée à 4 096 tokens et erreurs destinées à l'utilisateur sans journaliser le secret.
- Accès: professeur limité à ses propres supports et à l'historique de ses générations; étudiant en lecture seule sur les résumés de statut terminé auxquels son compte est explicitement autorisé; administrateur du module pour supervision.

### Résultats historiques sur le poste précédent

- `academic_ai` est installé et mis à jour dans `Ensiasd_ERP`; 7 tests Odoo ciblés passent. Les modèles sont enregistrés dans le registre vérifié.
- Le service Odoo fonctionne sous `LocalSystem`. Le chemin du dépôt a été ajouté à la configuration active et le service redémarré. La connexion HTTP renvoie 200.
- La variable Machine `GEMINI_API_KEY` est configurée. Un appel réel depuis le modèle Odoo a généré et sauvegardé un résumé avec `gemini-3.8-flash` dans PostgreSQL. Le résumé comprend les 7 sections prévues.
- La recette visuelle avec des sessions authentifiées professeur et étudiant n'a pas encore été réalisée. Le résumé réel initial reste visible dans l'historique. Le dernier essai de génération depuis le bouton n'a pas produit de nouvelle ligne visible et l'interface est restée sur « Loading ».
- Dépendances non installées: ni `google-genai` ni `python-docx`; le module n'en a pas besoin. L'installation de paquets dans Program Files a donc été évitée.
- Tarifs relevés le 16 décembre 2026: la page Google indique un palier gratuit pour Gemini 3.8 Flash, avec réutilisation possible du contenu pour l'amélioration des produits; au palier payant standard, 0,75 USD / million de tokens entrants et 3,75 USD / million sortants jusqu'au 31 décembre 2026, puis 1,50 USD et 7,50 USD à partir du 1er janvier 2027. Quotas projet à vérifier dans AI Studio; aucun budget n'est présumé.

### Limites de validation à ce stade

Syntaxe Python et structure XML vérifiées. L'installation effective, les tests Odoo, un appel réel Gemini et son enregistrement ORM/PostgreSQL initial ont été contrôlés. Reste la recette des sessions professeur/étudiant et la résolution du dernier clic UI bloqué avant clôture de la Phase 2.

## Phase 3 — données scolaires et migration terminée

- Les classeurs bruts demeurent dans `data/source/` et sont lus sans écriture. `migration/phase3_clean.py` produit des CSV de staging UTF-8 sous `data/cleaned/` et un journal détaillé des anomalies.
- Le staging retire les doublons exacts, convertit les dates/heures non normalisées et convertit les notes textuelles numériques. Il n'impute aucune donnée manquante, n'assimile pas une absence à zéro et ne recalcule pas les notes finales.
- `docs/PHASE3_DATA_QUALITY_REPORT.md` et `migration/PHASE3_MAPPING.md` consignent le profilage, le mapping effectif et les contrôles. Les données scolaires résident dans des modèles dédiés `academic_records` et sont conservées sous leur forme source nettoyée.
- `academic_records` dépend uniquement de `base`; les ACL d'import et de lecture/écriture sont limitées au groupe administrateur Odoo pour la Phase 3. Aucun utilisateur étudiant/professeur et aucune application standard n'ont été créés ou installés.
- Volumes vérifiés par ORM : 2 filières, 8 professeurs, 36 étudiants, 12 modules, 24 séances, 12 contrôles, 12 examens, 216 notes. Total : 322 enregistrements incluant les deux référentiels filière dérivés du classeur Modules_Filieres. Chaque enregistrement conserve le fichier et le numéro de ligne source.
- Importeur idempotent via identifiants externes dédiés `academic_records.migration_*`; une seconde exécution n'a créé aucun enregistrement et a validé les valeurs existantes. La base est explicitement contrôlée par le script et seule `Ensiasd_ERP` est acceptée.
- Trois tests Odoo du module passent (0 échec, 0 erreur). Les services Odoo et PostgreSQL étaient actifs et la connexion web à `Ensiasd_ERP` a répondu HTTP 200 lors du contrôle final.
- Politique de note finale observée : 214 lignes complètes correspondent à 40 % contrôle + 60 % examen, arrondies à un chiffre. Le cahier des charges ne confirme pas cette règle; les valeurs sources restent donc inchangées.
- Les notes manquantes, valeurs incomplètes et absence à l'examen sont distinguées grâce à des indicateurs de disponibilité. Aucun champ manquant n'a été imputé et aucune note finale n'a été recalculée; le motif 40/60 reste une observation non confirmée.
- La sauvegarde précédant l'import concernait exclusivement `Ensiasd_ERP`. Aucune base PostgreSQL préexistante protégée n'a été ciblée.

## Architecture cible recommandée

```text
Utilisateurs (administrateur, professeur, étudiant)
                     │
                     ▼
         Odoo 19 Community — service local
   ┌─────────────────┼────────────────────┐
   │ Contacts, Employés, Calendrier,      │ Modules personnalisés
   │ eLearning — installés                │ Academic Records, IA,
   │                                      │ Academic Integrations
   └─────────────────┼────────────────────┘
                     │ ORM Odoo
                     ▼
        PostgreSQL 17 — Ensiasd_ERP

Classeurs Excel → profilage/nettoyage/mapping → `academic_records` → ORM → PostgreSQL
```

Quatre applications Odoo standard sont retenues et installées : Contacts pour l'annuaire étudiant/professeur, Employés pour les fiches de professeur, Calendrier pour les contrôles/examens datés, et eLearning pour les espaces de cours. `addons/academic_integrations/` ajoute les liens ORM navigables entre ces applications et `academic_records`.

## Organisation de dépôt recommandée

Ne créer ces répertoires qu'au moment de la phase correspondante et après inspection de l'existant. Préserver les chemins et fichiers déjà présents.

```text
.
├── Projets.pdf
├── AGENTS.md
├── PROJECT_STATUS.md
├── TECHNICAL_ARCHITECTURE.md
├── addons/                         # modules Odoo personnalisés
│   ├── academic_ai/                # module IA installé sur Ensiasd_ERP
│   ├── academic_records/           # modèles scolaires Phase 3, installés et alimentés
│   └── academic_integrations/      # liens Contacts/Employés/Calendrier/eLearning
├── data/
│   ├── source/                     # sept classeurs sources créés en Phase 1
│   └── cleaned/                    # données nettoyées et traçables
├── migration/                      # scripts, mappings, rapports qualité
├── docs/                            # analyse, conception, décisions
├── screenshots/                     # captures réelles
├── tests/                            # scénarios et automatisation éventuelle
└── report/                           # rapport final PDF
```

Ce plan est indicatif et ne justifie pas de déplacer les fichiers déjà présents. Le chemin `C:\Users\YAHIYA BAKZIZ\Desktop\projet ERP\addons` est déjà déclaré dans la configuration active d'Odoo et `academic_ai` ainsi que `academic_records` y sont présents/installés.

Les sept classeurs de départ sont présents dans `data/source/`. Ils utilisent les identifiants `E###` pour les étudiants, `P###` pour les professeurs, les codes `GI`/`DSIA` pour les filières et un code unique par module. Le calendrier hebdomadaire comporte un cours et une séance TD/TP par module. Les anomalies déterministes ont été nettoyées et tracées en Phase 3; les valeurs manquantes et la règle de note finale restent à valider. Les fichiers sont fictifs.

## Composants et responsabilités

- **Odoo standard** : Contacts (`contacts`), Employés (`hr`), Calendrier (`calendar`) et eLearning (`website_slides`) sont installés dans `Ensiasd_ERP` et justifiés dans `docs/PHASE4_STANDARD_APPS.md`.
- **Module personnalisé** : gérer dépôt des supports, demande de résumé par action Odoo, appel réel au fournisseur/modèle IA, sauvegarde du résumé via ORM et consultation autorisée.
- **IA** : Google Gemini Developer API réel (`gemini-3.8-flash` par défaut) est intégré dans `academic_ai`; garder les secrets hors dépôt, traiter les erreurs et tracer l'historique utile sans exposer de données sensibles. La recette locale du 17 décembre est détaillée en tête de document.
- **Migration** : profiler les sept classeurs, dédupliquer et nettoyer avec règles explicites, produire mapping et métriques calculées, puis importer de manière contrôlée via ORM Odoo. Prévoir validation et reprise sans doublons.
- **PostgreSQL** : stockage persistant géré par Odoo. `Ensiasd_ERP` est la seule base dédiée au projet; effectuer toute opération de base sur cette base et uniquement selon la portée autorisée. Préserver les bases préexistantes listées dans `AGENTS.md`.
- **Accès** : rôles d'administration, professeur et étudiant; vérifier les règles d'accès serveur aux enregistrements et pièces jointes pour protéger supports et résumés.

## Modèle métier en place

Entités scolaires en place : Étudiant, Professeur, Filière, Module, Emploi du temps, Contrôle/Examen et Note dans `academic_records`; Contacts/Employés, événements Calendrier et cours eLearning sont rattachés par `academic_integrations`; les supports et résumés IA sont gérés dans `academic_ai`. Les identifiants de migration stables et les relations ORM sont documentés dans leurs mappings.

## Décisions restant à prendre

- Groupes et règles d'accès étudiant/professeur, avec des comptes de test, à valider pendant la recette prévue.
- Fournisseur IA/API ou modèle local, formats de cours, confidentialité et gestion des erreurs.
- Contenus réels pour les cours eLearning privés et contrôle de l'accès étudiant avant publication.
- Politique officielle de calcul des notes finales et traitement des absences.
- Stratégie complète de tests/recette, déploiement et conduite du changement.
- Recette authentifiée professeur/étudiant, captures des parcours réels et évaluation qualitative sur plusieurs cours.
- Relecture collective du rapport et création conjointe du dépôt GitHub; aucun lien source n'est encore disponible.

## Principes de sécurité et qualité

- Vérifier les permissions côté serveur; masquer une action seule n'est pas une protection.
- Protéger les secrets par configuration locale ou gestionnaire de secrets, jamais dans Git.
- Valider fichiers, formats et relations; garder une trace explicable des corrections et rejets.
- Ne déclarer comme résultat que ce qui a été mesuré ou vérifié sur l'instance réelle.
