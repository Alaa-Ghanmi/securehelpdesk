# SecureHelpDesk : laboratoire DevSecOps

> ⚠️ **APPLICATION VOLONTAIREMENT VULNÉRABLE. Elle n'est PAS sécurisée.**
> Usage local et pédagogique uniquement. Ne jamais l'exposer à Internet ou à un réseau partagé,
> ni y saisir de vrais mots de passe ou de vraies données personnelles.

Application de gestion de tickets (Flask, PostgreSQL, SQLAlchemy, Bootstrap). L'interface est en
anglais, la documentation en français.

## 1. Architecture

```
Navigateur ──HTTP (127.0.0.1:5000)──> Flask (gunicorn dans Docker) ──SQL──> PostgreSQL
```

| Fichier | Rôle |
|---|---|
| `wsgi.py` | Point d'entrée ; charge `.env` et crée l'application |
| `app/__init__.py` | Fabrique de l'application, extensions, pages d'erreur |
| `app/config.py` | Configuration lue dans l'environnement ; garde-fou `LAB_MODE` |
| `app/extensions.py` | Objets SQLAlchemy, Flask-Login, protection CSRF |
| `app/models.py` | Tables `users` et `tickets` |
| `app/decorators.py` | Contrôle des rôles (`roles_required`) |
| `app/auth.py` | Inscription, connexion, déconnexion |
| `app/tickets.py` | Liste, recherche, création, consultation, mise à jour |
| `app/admin.py` | Utilisateurs, affectation, édition et suppression de tickets |
| `app/debug.py` | Page de diagnostic (faille VULN-04) |
| `app/cli.py` | Commandes `init-db`, `seed`, `reset-db` |
| `app/templates/`, `app/static/` | Pages HTML ; Bootstrap 5 est copié localement (licence MIT) |
| `tests/` | Tests fonctionnels ; `tests/vulnerabilities/` pour les quatre failles |
| `security/` | Une fiche par faille |
| `docker/entrypoint.sh` | Prépare la base puis lance gunicorn |
| `docker/init-db.sh` | Crée le compte PostgreSQL non superutilisateur et les deux bases |
| `Dockerfile`, `.dockerignore` | Image en deux étapes, utilisateur non root |
| `docker-compose.yml` | Services `web` et `db`, publiés sur 127.0.0.1 seulement |
| `generate_env.py` | Génère un `.env` avec des secrets de test aléatoires |
| `.env.example` | Modèle des variables, sans valeur secrète |
| `requirements.txt`, `requirements-dev.txt` | Dépendances d'exécution et de test |
| `pytest.ini`, `.gitignore`, `.gitattributes` | Configuration des outils |

## 2. Prérequis
- Python 3.12 ou plus récent ;
- PostgreSQL (testé avec la version 16), installé localement **ou** lancé avec Docker ;
- Docker et Docker Compose v2 pour la version conteneurisée.

## 3. Lancement local (sans conteneur pour l'application)

Toutes les commandes se lancent depuis le dossier du projet.

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows PowerShell : .venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
python generate_env.py             # crée .env (une seule fois) ; Windows : python au lieu de python3
```

Préparer PostgreSQL (section 4), puis :

```bash
flask --app wsgi init-db
flask --app wsgi seed
flask --app wsgi run               # http://localhost:5000
```

N'utilisez ni `--host=0.0.0.0` ni `--debug` (le débogueur Werkzeug permet d'exécuter du code).

## 4. Configuration de la base de données

**Option A : PostgreSQL dans Docker (la plus simple)**

```bash
docker compose up -d db
```

Le compte `helpdesk` et les bases `helpdesk` et `helpdesk_test` sont créés au premier démarrage.

**Option B : PostgreSQL installé sur la machine**

Ouvrir `psql` en administrateur (Linux : `sudo -u postgres psql`) et exécuter, en remplaçant le
mot de passe par la valeur `DB_PASSWORD` de `.env` :

```sql
CREATE ROLE helpdesk LOGIN PASSWORD 'valeur_de_DB_PASSWORD';
CREATE DATABASE helpdesk OWNER helpdesk;
CREATE DATABASE helpdesk_test OWNER helpdesk;
```

Les deux options utilisent le port 5432 : n'en gardez qu'une active.

### Variables d'environnement

| Variable | Usage |
|---|---|
| `LAB_MODE` | Doit valoir `1`, sinon l'application refuse de démarrer |
| `SECRET_KEY` | Signature des sessions |
| `DATABASE_URL` | Connexion de l'application |
| `TEST_DATABASE_URL` | Base **effacée** par les tests ; son nom doit finir par `_test` |
| `SEED_PASSWORD` | Mot de passe des comptes de démonstration (8 caractères minimum) |
| `DB_PASSWORD`, `POSTGRES_ADMIN_PASSWORD` | Utilisés par Docker Compose |

`.env` est exclu de Git et de l'image. Ne le partagez pas.

## 5. Lancement avec Docker

```bash
python3 generate_env.py            # si .env n'existe pas encore
docker compose up --build -d
docker compose logs -f web
```

Ouvrir <http://localhost:5000>. La base est initialisée automatiquement. Arrêt :
`docker compose down`. Les ports sont liés à `127.0.0.1` : ne modifiez pas ce réglage.

## 6. Rôles

| Action | Client | Technicien | Administrateur |
|---|---|---|---|
| Créer un ticket | oui | non | non |
| Lister les tickets | les siens | ceux qui lui sont affectés | tous |
| Changer statut et priorité | non | tickets affectés | tous |
| Affecter, éditer, supprimer un ticket | non | non | oui |
| Créer, désactiver un utilisateur, changer un rôle | non | non | oui |

Ce tableau décrit les règles **voulues** ; VULN-01 et VULN-02 permettent de contourner la lecture.
L'auto-inscription crée toujours un client. Les comptes sont désactivés plutôt que supprimés.

Comptes de démonstration : `admin`, `tech1`, `tech2`, `alice`, `bob` (mot de passe :
`SEED_PASSWORD`).

Champs d'un ticket : titre, description, statut (`open`, `in_progress`, `resolved`, `closed`),
priorité (`low`, `medium`, `high`), date de création, client, technicien affecté.

## 7. Failles pédagogiques initiales

| ID | Faille | Fiche |
|---|---|---|
| VULN-01 | Injection SQL dans la recherche | [security/01](security/01-sql-injection.md) |
| VULN-02 | IDOR sur la consultation d'un ticket | [security/02](security/02-idor.md) |
| VULN-03 | XSS stocké dans la description | [security/03](security/03-stored-xss.md) |
| VULN-04 | Page de diagnostic ouverte, en-têtes absents | [security/04](security/04-misconfiguration.md) |

Voir aussi [les limites connues](security/README.md).

## 8. Tests

PostgreSQL doit être démarré et `TEST_DATABASE_URL` défini (fait par `generate_env.py`).

```bash
pytest                              # tout
pytest tests --ignore=tests/vulnerabilities   # fonctionnels seulement
pytest tests/vulnerabilities -v     # les quatre failles
```

Sur la version initiale, les quatre tests `test_secure_*` apparaissent en `xfail` : c'est normal,
cela signifie que la correction n'est pas encore faite. Un résultat « réussi » ne signifie pas que
l'application est sûre.

## 9. Réinitialiser la base

```bash
flask --app wsgi reset-db                       # local : efface, recrée, remplit
docker compose exec web flask --app wsgi reset-db   # Docker
docker compose down -v                          # Docker : supprime aussi le volume
```

Les mots de passe PostgreSQL sont fixés à la création du volume : si vous régénérez `.env`,
exécutez `docker compose down -v`.

## 10. Suite du projet (non réalisé ici)

D'après le cahier des charges, restent à faire : modèle de menace (STRIDE), pipeline CI avec
étape de sécurité bloquante (SAST, dépendances, image, secrets, IaC), gestion et rotation des
secrets, déploiement Kubernetes durci avec contrôle d'admission, DAST authentifié,
observabilité et plan de réponse à incident, rapport. Il demande aussi de **déclarer l'usage
d'outils d'IA** : une première version de ce code et de cette documentation a été produite avec
une IA (Claude) ; indiquez ce que votre équipe a relu et validé.
