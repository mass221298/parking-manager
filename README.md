# Parking Manager (Flask + SQLite)

Application web en Python (Flask) pour gérer un parking : parcs, tickets d'entrée/sortie, tarification et petit tableau de bord.
Idéal pour un portfolio : simple à lancer en local, déployable sur Render/Railway, et avec une petite API en JSON.

## Fonctionnalités
- CRUD des **parkings** (nom, capacité, tarif horaire).
- **Tickets**: entrée/sortie avec calcul automatique du montant (grille simple : 15 min gratuites, puis à la minute au prorata du tarif horaire, plafond journalier).
- **Tableau de bord** : occupation en temps réel, revenus du jour.
- **Auth** (Flask-Login) : un compte admin est créé au premier lancement (via variables `.env`).

## Démarrage rapide
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# (Optionnel) copier et éditer la config
cp .env.example .env

# Lancer
flask --app app.py --debug run
# puis ouvrez http://127.0.0.1:5000
```
Identifiants par défaut (si non modifiés dans `.env`) :
- Email: `admin@example.com`
- Mot de passe: `admin123`

## Déploiement rapide (Render en 5 min)
- Poussez ce repo sur **GitHub**.
- Sur Render.com > "New Web Service" > Connectez le repo.
- Build: `pip install -r requirements.txt`
- Start: `gunicorn -w 2 -b 0.0.0.0:10000 app:app` (ou `flask run` avec Procfile)
- Ajoutez les variables d'environnement `SECRET_KEY`, `DEFAULT_ADMIN_EMAIL`, `DEFAULT_ADMIN_PASSWORD`.
- Activez le disque persistant ou une base managée si besoin.

## API JSON (samples)
- `GET /api/lots` → liste des parkings
- `GET /api/tickets?status=open|closed`
- `POST /api/tickets` → `{ "lot_id": 1, "plate": "AA-123-BB" }`
- `POST /api/tickets/<id>/close` → clôture le ticket et calcule le montant

## Licence
MIT
