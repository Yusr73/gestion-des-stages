
# Gestion des stages

API REST de gestion des stages et des candidatures.

## Technologies
- Python 3.13
- FastAPI
- Uvicorn
- Pytest
- GitHub Actions

## Architecture
- routes: gestion des requêtes HTTP
- services: logique métier
- repositories: accès aux données
- models: modèles de données

## Installation
```bash
python -m venv .venv
pip install -r requirements.txt

## Configuration
Copiez `.env.example` vers `.env` puis renseignez au minimum :
- `APP_SECRET` : clé de signature des jetons
- `RH_EMAIL` / `RH_PASSWORD` : compte RH créé au démarrage de l'API (une seule fois)
- `DATABASE_PATH` (optionnel) : fichier SQLite, `stages.db` par défaut. Les données sont conservées entre les redémarrages
- `SMTP_*` : envoi des e-mails de décision (Sprint 1)

## Lancer le projet
```bash
uvicorn app.main:app --reload          # API sur http://127.0.0.1:8000 (docs : /docs)
python -m http.server 5500 --directory frontend   # interface RH sur http://localhost:5500
python -m pytest -v                    # tests
```
- **Espace RH** : http://localhost:5500/index.html — connexion avec `RH_EMAIL` / `RH_PASSWORD`
- **Espace étudiant** : http://localhost:5500/etudiant.html — création de compte libre, consultation des offres, dépôt de candidature (CV PDF + lettre) et suivi du statut

## Endpoints (Sprint 2)
| Endpoint | Rôle | Story |
|---|---|---|
| `POST /auth/register`, `POST /auth/login` | public | US02 |
| `POST /offres` | RH | US03 |
| `GET /offres` (offres ouvertes) | connecté | US04 |
| `POST /candidatures` (`offre_id`, `cv` PDF ≤ 5 Mo, `lettre`) | ETUDIANT | US05 |
| `GET /candidatures/me`, `GET /candidatures/{id}/statut` | ETUDIANT | US10 |
| `GET /candidatures`, `GET /candidatures/{id}`, `POST /candidatures/{id}/accepter\|refuser` | RH | Sprint 1 |

Les requêtes protégées doivent envoyer l'en-tête `Authorization: Bearer <jeton>`.
