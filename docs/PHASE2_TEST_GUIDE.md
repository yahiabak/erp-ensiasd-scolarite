# Recette locale — IA et eLearning (17 décembre 2026)

## Accéder aux quatre profils

Utiliser http://127.0.0.1:8079 sur le poste de recette. Les scripts locaux dépendent du profil Windows qui a créé les comptes. Les mots de passe aléatoires sont protégés par DPAPI hors du projet. Pour ouvrir un navigateur isolé depuis PowerShell, choisir une ligne par session.

```powershell
$v = "$env:LOCALAPPDATA\EnsiasdValidation"
& "$v\demarrer.ps1" # si le serveur est arrêté
& "$v\ouvrir.ps1" admin
& "$v\ouvrir.ps1" prof
& "$v\ouvrir.ps1" student
& "$v\ouvrir.ps1" other
```

1. Administrateur — ouvrir **Données académiques → Tableau de bord**, puis la vue pivot. Le total attendu est 36. Vérifier les rôles dans **Paramètres → Utilisateurs** et les 12 espaces dans **eLearning**.
2. Professeur — ouvrir **Résumés IA → Supports de cours → Réseaux informatiques — TCP/IP**. Vérifier le propriétaire et l’étudiante autorisée. Le professeur ne doit pas accéder aux dossiers scolaires.
3. Étudiante inscrite — ouvrir **Mes cours** sur `/slides`. Consulter Recherche dichotomique, Python et listes, TCP et UDP. Copier le lien de la dernière leçon.
4. Étudiant hors groupe — essayer le même lien. Odoo doit rediriger sans afficher le texte de la leçon. Aucun des deux comptes étudiants ne doit pouvoir lire les supports ni déclencher la génération.

## Générer un résumé réel

Le résumé n° 5 est déjà consultable dans **Résumés IA → Résumés autorisés**. Aucune clé n’est nécessaire pour le relire. La recette a réussi avec `gemini-3.1-flash-lite`. La capture 07b montre un échec antérieur sous Gemini 3.8 Flash.

Pour une nouvelle génération après arrêt de l’instance, exécuter le lanceur local suivant dans PowerShell. Il redémarre uniquement le processus de recette 8079, demande une clé en saisie masquée et sélectionne le modèle validé. Attendre la fin des travaux en cours avant de le lancer.

```powershell
& "$env:LOCALAPPDATA\EnsiasdValidation\session-lite.ps1"
```

La clé reste en mémoire pour la durée du processus. Ne pas la coller dans la ligne de commande, le dépôt ou le chat.

Ouvrir le support existant comme professeur. Pour un nouveau support, utiliser le fichier fictif `docs/exemples/cours_reseaux_demo.txt` et ajouter le compte étudiant inscrit. Chaque demande peut consommer du quota et transmet le texte à Google.

1. Cliquer une fois sur **Générer un résumé avec Gemini**. La fiche doit passer à **En cours** sans attendre la réponse de Google.
2. Cliquer sur **Actualiser le traitement** après exécution de la tâche. Si la clé manque, contrôler le message de configuration et l’absence de nouvelle ligne.
3. Avec une clé valide, exiger une nouvelle ligne dans **Historique**. Ouvrir le résumé, contrôler le modèle, les notions TCP/IP et la fidélité au support. Recharger la fiche et vérifier la persistance.
4. Comme étudiante inscrite, ouvrir **Résumés IA → Résumés autorisés** et lire ce résumé. Vérifier que l’autre étudiant ne le voit pas. Un statut « En cours » ou un test d’accès utilisant des données temporaires ne valide pas Gemini.

## Données et dépenses

Le fichier de démonstration est fictif. La génération envoie le texte extrait à Google Gemini. Le modèle par défaut est `gemini-3.8-flash`; une seule requête courte est suffisante pour cette recette. Vérifier le palier et le quota du projet dans AI Studio avant la génération. Le module n'utilise pas l'ancrage Google Search.

La documentation Google consultée le 16 décembre 2026 affiche le palier gratuit à 0 USD pour le modèle standard `gemini-3.8-flash`; le palier payant standard est tarifé à 0,75 USD / million de tokens entrants et 3,75 USD / million de tokens sortants jusqu'au 31 décembre 2026, puis 1,50 USD et 7,50 USD à compter du 1er janvier 2027. Les limites d'appels dépendent du projet et du palier actif; vérifiez-les dans [AI Studio](https://aistudio.google.com/rate-limit?timeRange=last-28-days) avant la recette. Les contenus du palier gratuit peuvent être utilisés par Google pour améliorer ses produits; le palier payant est indiqué comme non utilisé à cette fin dans la [tarification officielle](https://ai.google.dev/gemini-api/docs/pricing).
