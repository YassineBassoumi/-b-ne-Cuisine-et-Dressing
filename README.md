# Ébène Cuisine et Dressing — Calculateur de Coût & Bon de Commande

Application web (PC & Tablette) pour la société **Univers Crème / Ébène Cuisine et Dressing** (Tour Bleue, Hammamet).

## Architecture

- **Frontend** : Vue 3 (Vite + Pinia + Vue Router) + **PDFMake** (génération du Bon de Commande conforme Tunisie)
- **Backend** : Python **FastAPI** + SQLAlchemy 2
- **Base de données** : **PostgreSQL** (via `docker-compose.yml` ou instance PostgreSQL locale)

## Démarrage rapide

### 1. Lancer PostgreSQL
```bash
docker compose up -d
```

### 2. Lancer le Backend (FastAPI)
```bash
cd backend
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload --port 8000
```
Au démarrage, la base de données est initialisée automatiquement avec des données de référence issues de votre fichier Excel (`2500x1820` à `190 TND`, quincaillerie `acce` / `PROMODAR`) ainsi que des tarifs provisoires modifiables pour les façades, couleurs et coulisses de tiroirs.

### 3. Lancer le Frontend (Vue.js)
```bash
cd frontend
npm install
npm run dev
```
Ouvrir l'application sur `http://localhost:5173` (accessible aussi depuis une tablette sur le même réseau Wi-Fi avec `npm run dev -- --host`).

### 4. Lancer les tests du moteur de calcul
```bash
cd backend
pytest
```
