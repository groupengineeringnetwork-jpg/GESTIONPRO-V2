<<<<<<< HEAD
# GESTIONPRO — MVP SaaS de gestion PME

Application web multi-entreprises pour suivre les produits, stocks, ventes, clients et dépenses. Interface en français, montants en FCFA par défaut.

## 1. Prérequis
- Python 3.10 ou plus récent
- Visual Studio Code (facultatif)
- Connexion Internet au premier lancement pour installer les dépendances

## 2. Installation sous Windows
Ouvrir PowerShell dans le dossier `gestionpro` puis exécuter :

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
uvicorn main:app --reload
```

Si PowerShell bloque l'activation :

```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m uvicorn main:app --reload
```

## 3. Installation sous macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Ouvrir ensuite http://127.0.0.1:8000 et créer le compte de la première entreprise.

## 4. Parcours de test
1. Créer une entreprise et un compte administrateur.
2. Aller dans **Produits & stock** et ajouter un article (ex. Eau minérale, quantité 20, prix 500).
3. Ajouter un client dans **Clients**.
4. Enregistrer une vente de 2 unités dans **Ventes** : le stock doit passer à 18.
5. Ajouter une dépense dans **Dépenses**.
6. Revenir au tableau de bord : les indicateurs sont calculés à partir des ventes et dépenses enregistrées.

## 5. Données et isolation
- La base locale SQLite est créée automatiquement dans `gestionpro.db`.
- Les données métiers sont filtrées par entreprise (`company_id`) dans les routes de l'application.
- Chaque utilisateur créé via l'inscription reçoit son propre espace entreprise.
- Pour réinitialiser les données de test, arrêter le serveur et supprimer `gestionpro.db`.

## 6. Préparation avant mise en production
Ce dépôt est un MVP de démonstration/test, pas encore une version prête à accueillir des clients payants. Avant toute mise en ligne publique :
- définir `SESSION_SECRET` avec une valeur aléatoire forte et garder ce secret confidentiel ;
- activer HTTPS et `COOKIE_SECURE=true` ;
- utiliser PostgreSQL via `DATABASE_URL` ;
- ajouter une protection CSRF aux formulaires, limitation des tentatives de connexion, réinitialisation du mot de passe et journal d'audit ;
- mettre en place sauvegardes, surveillance, tests automatisés et politique de confidentialité ;
- faire auditer l'isolation multi-entreprises et les permissions ;
- intégrer un prestataire de paiement Mobile Money et vérifier les notifications de paiement côté serveur avant d'activer les abonnements.

## 7. Architecture
- `main.py` : modèles de données, authentification et routes FastAPI
- `templates/` : pages HTML Jinja2
- `static/style.css` : interface responsive
- `requirements.txt` : dépendances Python

Vérification rapide : http://127.0.0.1:8000/health doit retourner `{"status":"ok","app":"GESTIONPRO","version":"0.1.0"}`.
=======
# GESTIONPRO-V2
Application SaaS de gestion commerciale et financière pour PME. Visibility
>>>>>>> ff021e63c61f9187d7c50721b30a6df3bd4abb88
