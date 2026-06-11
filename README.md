# VYGC - Système de vérification

Application de vérification de coupons avec workflow email :

1. L'utilisateur remplit le formulaire sur le site
2. Les données sont enregistrées en base PostgreSQL
3. Un email est envoyé au vérificateur avec boutons **Approuver** / **Refuser**
4. Le client reçoit ensuite un email de confirmation ou de refus

## Stack

- **Frontend** : React + Vite (assistant intégré)
- **Backend** : Python FastAPI
- **Base de données** : PostgreSQL + Alembic (migrations)
- **Infra** : Docker Compose

## Démarrage rapide

```bash
# 1. Copier la configuration
cp .env.example .env

# 2. Renseigner SMTP_PASS dans .env (mot de passe d'application Gmail)

# 3. Lancer tout le projet
docker compose up --build
```

Services :

- Frontend : http://localhost:5174
- API : http://localhost:8001
- Docs API : http://localhost:8001/docs

## Configuration (.env)

| Variable | Description |
|----------|-------------|
| `DATABASE_URL` | Connexion PostgreSQL |
| `BACKEND_URL` | URL publique du backend (liens approve/reject dans les emails) |
| `CLIENT_URL` | URL(s) frontend autorisée(s) par CORS |
| `SMTP_USER` | Compte Gmail d'envoi |
| `SMTP_PASS` | Mot de passe d'application Gmail |
| `REVIEWER_EMAIL` | Email qui reçoit les demandes à vérifier |

## Développement local (sans Docker)

### Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

## Déploiement (Netlify / Hostinger)

- **Hostinger VPS** : voir **[HOSTINGER.md](./HOSTINGER.md)** (guide complet)
- **Netlify** : voir **[DEPLOYMENT.md](./DEPLOYMENT.md)**

## Migrations

```bash
cd backend
alembic revision --autogenerate -m "description"
alembic upgrade head
```

## Flux de vérification

```mermaid
sequenceDiagram
    participant U as Utilisateur
    participant F as Frontend
    participant B as Backend
    participant D as PostgreSQL
    participant R as Email vérificateur

    U->>F: Remplit le formulaire
    F->>B: POST /api/submissions
    B->>D: Enregistre (status=pending)
    B->>R: Email avec liens Approuver/Refuser
    R->>B: Clic Approuver ou Refuser
    B->>D: Met à jour le statut
    B->>U: Email de confirmation ou refus
```
