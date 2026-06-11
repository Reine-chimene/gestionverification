# Guide de déploiement (Netlify + Hostinger)

## Pourquoi vous aviez l'erreur 404 ?

L'erreur **"Page not found"** sur Netlify arrive quand :

1. Le dossier publié est incorrect (ex. racine du projet au lieu de `frontend/dist`)
2. Le build React n'a pas été lancé (`npm run build`)
3. Les redirections SPA ne sont pas configurées

Ce projet inclut déjà la correction (`netlify.toml`, `_redirects`, `.htaccess`).

---

## Option A — Netlify (frontend seulement)

Le backend Python **ne tourne pas** sur Netlify. Il faut l'héberger ailleurs (Hostinger VPS, Render, etc.).

### Étapes Netlify

1. Connectez le dépôt GitHub à Netlify
2. Netlify détecte automatiquement `netlify.toml` :
   - Base directory : `frontend`
   - Build : `npm ci && npm run build`
   - Publish : `dist`
3. Ajoutez la variable d'environnement :
   - `VITE_API_URL` = URL de votre API (ex. `https://api.votredomaine.com`)
4. Déployez

### Vérification

- Ouvrir `https://votre-site.netlify.app` → le formulaire VYGC s'affiche
- Pas de page 404 Netlify

---

## Option B — Hostinger (recommandé pour tout héberger)

### B1. Hostinger VPS (frontend + backend + base de données)

C'est la meilleure option pour tout faire fonctionner ensemble.

```bash
# Sur le VPS Hostinger
git clone <votre-repo>
cd verification-master
cp .env.example .env
nano .env
```

Dans `.env`, mettez vos vrais domaines :

```env
BACKEND_URL=https://api.votredomaine.com
CLIENT_URL=https://votredomaine.com
DATABASE_URL=postgresql://vygc:vygc_secret@db:5432/vygc
SMTP_USER=verif.solde2recharge@gmail.com
SMTP_PASS=votre_mot_de_passe_application
REVIEWER_EMAIL=verif.solde2recharge@gmail.com
```

```bash
docker compose up --build -d
```

Configurez DNS chez Hostinger :

| Sous-domaine | Type | Cible |
|--------------|------|-------|
| `@` ou `www` | A | IP du VPS |
| `api` | A | IP du VPS |

Sur le VPS, placez un reverse proxy (Nginx/Caddy) :

- `votredomaine.com` → port `5174` (frontend)
- `api.votredomaine.com` → port `8001` (backend)

### B2. Hostinger hébergement web (statique uniquement)

Hébergement mutualisé = **fichiers statiques seulement**.

1. Sur votre PC, build le frontend :

```bash
cd frontend
npm install
# Remplacez par l'URL réelle de votre API
set VITE_API_URL=https://api.votredomaine.com
npm run build
```

2. Uploadez **tout le contenu** de `frontend/dist/` dans `public_html/` (File Manager Hostinger)
3. Vérifiez que `.htaccess` est bien présent dans `public_html/`
4. Hébergez le backend sur un VPS Hostinger (Option B1) ou un service cloud

---

## Checklist avant mise en ligne

- [ ] `npm run build` fonctionne sans erreur
- [ ] `VITE_API_URL` pointe vers l'API en production
- [ ] `CLIENT_URL` dans le backend contient votre domaine frontend
- [ ] `BACKEND_URL` = URL publique de l'API (liens email Approuver/Refuser)
- [ ] SMTP Gmail configuré (mot de passe d'application)
- [ ] Test : soumission formulaire → email reçu → clic Approuver fonctionne

## Test rapide après déploiement

```bash
curl https://api.votredomaine.com/api/health
```

Réponse attendue :

```json
{"status":"ok","database":"connected"}
```
