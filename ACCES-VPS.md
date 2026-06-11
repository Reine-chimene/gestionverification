# Accès rapide VPS — après `docker compose up -d`

## 1. Trouver l'IP de votre VPS

Sur le VPS :
```bash
curl -4 ifconfig.me
```

Ou dans le panel Hostinger : **VPS → Aperçu → Adresse IP**

Exemple : `123.45.67.89`

---

## 2. Ouvrir les ports du pare-feu

Sur le VPS :
```bash
ufw allow 22
ufw allow 5174
ufw allow 8001
ufw enable
ufw status
```

Dans **Hostinger hPanel → VPS → Pare-feu**, autorisez aussi les ports **5174** et **8001**.

---

## 3. Vérifier que Docker tourne

```bash
cd /opt/gestionverification   # ou le dossier où vous avez cloné le projet
docker compose ps
```

Tous les services doivent être **Up** :
- `vygc-db`
- `vygc-backend`
- `vygc-frontend`

Test local sur le VPS :
```bash
curl http://localhost:8001/api/health
```

Réponse attendue : `{"status":"ok",...}`

---

## 4. Vos liens d'accès (remplacez VOTRE_IP)

| Service | Lien |
|---------|------|
| **Site (formulaire client)** | `http://VOTRE_IP:5174` |
| **API backend** | `http://VOTRE_IP:8001` |
| **Test santé API** | `http://VOTRE_IP:8001/api/health` |
| **Documentation API** | `http://VOTRE_IP:8001/docs` |

**Exemple concret** si votre IP est `123.45.67.89` :
- Site : http://123.45.67.89:5174
- API : http://123.45.67.89:8001

---

## 5. Mettre à jour le `.env` (obligatoire pour les emails)

```bash
nano .env
```

Remplacez par votre vraie IP ou domaine :

```env
CLIENT_URL=http://123.45.67.89:5174
```

Puis redémarrez :
```bash
docker compose down
docker compose up -d --build
```

> Les boutons **Approuver / Refuser** utilisent `CLIENT_URL` + `/api/approve/...`
> Exemple de lien : `http://123.45.67.89:5174/api/approve/APPROVE_xxxxx`
>
> **Important** : les anciens emails (avant correction) ont des liens invalides.
> Faites une **nouvelle soumission test** après la mise à jour.

### Test du lien Approuver

```bash
curl -I http://123.45.67.89:5174/api/health
```

Doit répondre `HTTP/1.1 200 OK`. Si ça échoue, ouvrez le port **5174** (pas seulement 8001).

---

## 6. Avec un nom de domaine (recommandé)

Si vous avez `monsite.com` :

1. DNS Hostinger → enregistrement **A** `@` → IP du VPS
2. DNS → enregistrement **A** `api` → IP du VPS
3. Installez Nginx + SSL (voir `HOSTINGER.md`)
4. Mettez dans `.env` :
```env
BACKEND_URL=https://api.monsite.com
CLIENT_URL=https://monsite.com
```

Liens finaux :
- Site : `https://monsite.com`
- API : `https://api.monsite.com`

---

## 7. Test complet

1. Ouvrez `http://VOTRE_IP:5174` dans le navigateur
2. Remplissez le formulaire
3. Vérifiez l'email sur `verif.solde2recharge@gmail.com`
4. Cliquez **Approuver** ou **Refuser**
5. Le client reçoit l'email correspondant

---

## Problèmes fréquents

| Problème | Solution |
|----------|----------|
| Page ne s'ouvre pas | Ouvrir ports 5174 et 8001 (ufw + pare-feu Hostinger) |
| Formulaire ne s'envoie pas | Vérifier `curl http://localhost:8001/api/health` sur le VPS |
| Boutons email « site inaccessible » | Mettre `CLIENT_URL=http://VOTRE_IP:5174` dans `.env`, puis `docker compose up -d --build`. Refaire un test (nouvel email). |
| Boutons email ne marchent pas | Vérifier `curl http://VOTRE_IP:5174/api/health` depuis votre téléphone |
| Email non reçu | Vérifier `SMTP_PASS` dans `.env` |
