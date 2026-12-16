# GESTIONPRO V2 — SaaS de gestion des PME

Application web multi-entreprises pour la gestion commerciale et financière des PME en Afrique.

Interface en français et devise FCFA par défaut.

## Fonctionnalités
- Gestion des entreprises et utilisateurs
- Gestion des produits et stocks
- Gestion des ventes
- Gestion des clients
- Gestion des dépenses
- Tableau de bord de gestion

## Prérequis
- Python 3.10 ou plus récent
- Visual Studio Code (facultatif)

## Installation sous Windows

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

## Installation sous Linux / macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Ouvrir ensuite : http://127.0.0.1:8000

## Vérification de santé

L'adresse suivante doit retourner :

http://127.0.0.1:8000/health

```json
{"status":"ok","app":"GESTIONPRO","version":"0.1.0"}
```

## Architecture

- `main.py` : application FastAPI, authentification et routes.
- `templates/` : pages HTML Jinja2.
- `static/style.css` : interface graphique.
- `requirements.txt` : dépendances Python.

## Configuration de production

Variables d'environnement :

- `SESSION_SECRET` : secret de session.
- `DATABASE_URL` : adresse de la base de données.
- `COOKIE_SECURE` : activation des cookies sécurisés.
- `SUPERADMIN_EMAIL` : adresse du super administrateur.
- `SUPERADMIN_PASSWORD` : mot de passe du super administrateur.

Ne jamais publier les mots de passe ou secrets dans GitHub.

## Déploiement

Hébergement Cloud prévu sur Render.

GESTIONPRO V2 est un MVP en évolution. Une vérification de sécurité, des sauvegardes et des tests sont nécessaires avant une commercialisation à grande échelle.
