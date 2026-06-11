# Déploiement Hostinger — gestionverification

Guide pour déployer le projet sur **Hostinger VPS** (recommandé pour frontend + backend + emails).

> L'hébergement web mutualisé Hostinger ne supporte pas Python/FastAPI. Utilisez un **VPS Hostinger**.

---

## 1. Prérequis

- VPS Hostinger (Ubuntu 22.04+)
- Domaine pointé vers l'IP du VPS
- Accès SSH
- Compte GitHub : https://github.com/Reine-chimene/gestionverification

---

## 2. Connexion SSH au VPS

```bash
ssh root@VOTRE_IP_VPS
```

---

## 3. Installer Docker

```bash
apt update && apt upgrade -y
curl -fsSL https://get.docker.com | sh
apt install -y docker-compose-plugin git
```

---

## 4. Cloner le projet

```bash
cd /opt
git clone https://github.com/Reine-chimene/gestionverification.git
cd gestionverification
cp .env.example .env
nano .env
```

### Variables `.env` en production

```env
DATABASE_URL=postgresql://vygc:vygc_secret@db:5432/vygc
BACKEND_URL=https://api.votredomaine.com
CLIENT_URL=https://votredomaine.com

SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=verif.solde2recharge@gmail.com
SMTP_PASS=votre_mot_de_passe_application
REVIEWER_EMAIL=verif.solde2recharge@gmail.com
```

---

## 5. Lancer l'application

```bash
docker compose up --build -d
docker compose ps
```

Vérification :

```bash
curl http://localhost:8001/api/health
```

---

## 6. Reverse proxy Nginx (HTTPS)

Installez Nginx + Certbot :

```bash
apt install -y nginx certbot python3-certbot-nginx
```

Créez `/etc/nginx/sites-available/vygc` :

```nginx
server {
    listen 80;
    server_name votredomaine.com www.votredomaine.com;

    location / {
        proxy_pass http://127.0.0.1:5174;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}

server {
    listen 80;
    server_name api.votredomaine.com;

    location / {
        proxy_pass http://127.0.0.1:8001;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

Activez le site :

```bash
ln -s /etc/nginx/sites-available/vygc /etc/nginx/sites-enabled/
nginx -t && systemctl reload nginx
certbot --nginx -d votredomaine.com -d www.votredomaine.com -d api.votredomaine.com
```

---

## 7. DNS Hostinger (hPanel)

| Type | Nom | Valeur |
|------|-----|--------|
| A | @ | IP du VPS |
| A | www | IP du VPS |
| A | api | IP du VPS |

---

## 8. Build frontend avec l'URL API (si rebuild manuel)

```bash
cd frontend
npm install
VITE_API_URL=https://api.votredomaine.com npm run build
```

Avec Docker, le proxy nginx interne gère `/api` automatiquement.

---

## 9. Mise à jour après un push GitHub

```bash
cd /opt/gestionverification
git pull
docker compose up --build -d
```

---

## 10. Test complet

1. Ouvrir `https://votredomaine.com` → formulaire VYGC
2. Soumettre une demande test
3. Vérifier l'email sur `verif.solde2recharge@gmail.com`
4. Cliquer **APPROUVER** ou **REFUSER**
5. Vérifier l'email reçu par le client

---

## Option : frontend statique sur hébergement Hostinger

Si vous gardez le VPS uniquement pour l'API :

1. Build local : `cd frontend && VITE_API_URL=https://api.votredomaine.com npm run build`
2. Uploadez le contenu de `frontend/dist/` dans `public_html/` via File Manager
3. Vérifiez que `.htaccess` est présent (évite le 404)
