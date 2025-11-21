# 🌍 EcoTrack - API de Surveillance Environnementale

API REST complète pour la collecte, l'analyse et la visualisation de données de qualité de l'air en temps réel.

![Python](https://img.shields.io/badge/Python-3.13-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104-green)
![SQLite](https://img.shields.io/badge/SQLite-3-lightgrey)
![License](https://img.shields.io/badge/License-MIT-yellow)

## 📋 Table des Matières

- [Fonctionnalités](#-fonctionnalités)
- [Architecture](#-architecture)
- [Installation](#-installation)
- [Configuration](#-configuration)
- [Utilisation](#-utilisation)
- [API Endpoints](#-api-endpoints)
- [Sources de Données](#-sources-de-données)
- [Tests](#-tests)
- [Auteur](#-auteur)

## ✨ Fonctionnalités

### 🔐 Authentification & Autorisation
- Système JWT (JSON Web Tokens)
- Rôles utilisateurs : User / Admin
- Endpoints protégés par permission

### 📊 Gestion des Données
- **Indicateurs** : PM10, PM2.5, CO, NO₂, O₃, SO₂, NH₃
- **Zones géographiques** : Localisation GPS des mesures
- **Sources** : Open-Meteo, OpenWeather
- **Utilisateurs** : Gestion complète (CRUD)

### 📈 Statistiques & Analyse
- Moyennes, min, max par type d'indicateur
- Tendances temporelles (7-365 jours)
- Comparaison multi-sources
- Dashboard en temps réel

### 🔄 Ingestion de Données
- **Automatique** : Script Python avec appels API externes
- **Manuelle** : Upload CSV via interface
- **Planifiable** : Exécution en background

### 🎨 Interface Frontend
- Dashboard responsive HTML/CSS/JS
- Authentification utilisateur
- Filtres et pagination
- Export CSV
- Panel administrateur

## 🏗️ Architecture

```
TpCarlosRodriguesDias/
│
├── app/
│   ├── core/              # Configuration & DB
│   │   ├── config.py      # Variables d'environnement
│   │   ├── database.py    # Connexion SQLite
│   │   ├── security.py    # JWT & Hashing
│   │   └── .env           # Clés API (non versionné)
│   │
│   ├── models/            # Modèles SQLAlchemy
│   │   ├── user.py
│   │   ├── indicator.py
│   │   ├── zone.py
│   │   └── source.py
│   │
│   ├── schemas/           # Schémas Pydantic
│   │   ├── user.py
│   │   ├── indicator.py
│   │   ├── zone.py
│   │   └── source.py
│   │
│   ├── routers/           # Endpoints API
│   │   ├── auth.py        # Login / Register
│   │   ├── users.py       # CRUD Utilisateurs
│   │   ├── indicators.py  # CRUD Indicateurs
│   │   ├── zones.py       # CRUD Zones
│   │   ├── sources.py     # CRUD Sources
│   │   ├── stats.py       # Statistiques
│   │   └── ingestion.py   # Import données
│   │
│   ├── services/          # Logique métier
│   │   ├── user_service.py
│   │   └── indicator_service.py
│   │
│   ├── dependencies/      # Dépendances FastAPI
│   │   └── deps.py        # Auth guards
│   │
│   ├── ingestion/         # Scripts d'import
│   │   └── script.py      # Fetch Open-Meteo & OpenWeather
│   │
│   └── main.py            # Point d'entrée FastAPI
│
├── frontend/
│   └── index.html         # Dashboard web
│
├── tests/                 # Tests unitaires
│   └── test_*.py
│
├── init_db.py             # Initialisation BDD
├── requirements.txt       # Dépendances Python
├── ecotrack.db            # Base de données SQLite
└── README.md              # Ce fichier
```

## 🚀 Installation

### Prérequis

- Python 3.9+
- pip
- Git (optionnel)

### Étapes

1. **Cloner le projet**
   ```bash
   git clone <url-du-repo>
   cd TpCarlosRodriguesDias
   ```

2. **Créer l'environnement virtuel**
   ```bash
   python -m venv venv
   
   # Windows
   .\venv\Scripts\activate
   
   # Linux/Mac
   source venv/bin/activate
   ```

3. **Installer les dépendances**
   ```bash
   pip install -r requirements.txt
   ```

4. **Initialiser la base de données**
   ```bash
   python init_db.py
   ```
   
   Comptes créés par défaut :
   - Admin : `admin@ecotrack.com` / `admin123`
   - User : `user@ecotrack.com` / `user123`

## ⚙️ Configuration

### Variables d'environnement

Créez le fichier `app/core/.env` :

```env
# JWT
SECRET_KEY=your-super-secret-key-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# OpenWeather API
OPENWEATHER_API_KEY=your-api-key-here
```

Pour obtenir une clé OpenWeather :
1. Inscrivez-vous sur https://openweathermap.org/api
2. Créez une clé API gratuite
3. Ajoutez-la dans `.env`

## 💻 Utilisation

### Lancer l'API

```bash
uvicorn app.main:app --reload
```

L'API sera accessible sur :
- **Base URL** : http://localhost:8000
- **Documentation interactive** : http://localhost:8000/docs
- **Redoc** : http://localhost:8000/redoc

### Lancer le Frontend

Ouvrez simplement le fichier dans votre navigateur :
```bash
# Windows
start frontend/index.html

# Linux
xdg-open frontend/index.html

# Mac
open frontend/index.html
```

### Ingestion de données

**Manuelle via script :**
```bash
python -m app.ingestion.script
```

**Via l'API (nécessite token admin) :**
```bash
curl -X POST "http://localhost:8000/api/v1/ingestion/trigger" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Via le frontend :**
Connectez-vous en tant qu'admin et cliquez sur "Lancer Ingestion"

## 🔌 API Endpoints

### Authentification

| Méthode | Endpoint | Description | Auth |
|---------|----------|-------------|------|
| POST | `/api/v1/auth/register` | Créer un compte | ❌ |
| POST | `/api/v1/auth/login` | Se connecter | ❌ |
| GET | `/api/v1/auth/me` | Profil utilisateur | ✅ |

### Indicateurs

| Méthode | Endpoint | Description | Auth |
|---------|----------|-------------|------|
| GET | `/api/v1/indicators/` | Liste paginée + filtres | ✅ |
| GET | `/api/v1/indicators/export/csv` | Export CSV | 👑 Admin |
| POST | `/api/v1/indicators/` | Créer indicateur | ✅ |
| PUT | `/api/v1/indicators/{id}` | Modifier | ✅ |
| DELETE | `/api/v1/indicators/{id}` | Supprimer | ✅ |

### Statistiques

| Méthode | Endpoint | Description | Auth |
|---------|----------|-------------|------|
| GET | `/api/v1/stats/overview` | Vue d'ensemble | ✅ |
| GET | `/api/v1/stats/trends` | Tendances temporelles | ✅ |
| GET | `/api/v1/stats/comparison` | Comparaison multi-types | ✅ |

### Utilisateurs (Admin uniquement)

| Méthode | Endpoint | Description | Auth |
|---------|----------|-------------|------|
| GET | `/api/v1/users/` | Liste utilisateurs | 👑 |
| GET | `/api/v1/users/{id}` | Détails utilisateur | 👑 |
| PUT | `/api/v1/users/{id}` | Modifier | 👑 |
| DELETE | `/api/v1/users/{id}` | Supprimer | 👑 |

### Zones & Sources (Admin)

| Méthode | Endpoint | Description | Auth |
|---------|----------|-------------|------|
| GET | `/api/v1/zones/` | Liste zones | ✅ |
| POST | `/api/v1/zones/` | Créer zone | 👑 |
| GET | `/api/v1/sources/` | Liste sources | ✅ |
| POST | `/api/v1/sources/` | Créer source | 👑 |

## 🌐 Sources de Données

### Open-Meteo Air Quality API

- **URL** : https://air-quality-api.open-meteo.com
- **Polluants** : PM10, PM2.5, CO, NO₂, O₃
- **Avantages** : Gratuit, historique 5 jours, pas de limite
- **Format** : JSON, données horaires

### OpenWeather Air Pollution API

- **URL** : http://api.openweathermap.org/data/2.5/air_pollution
- **Polluants** : PM10, PM2.5, CO, NO₂, SO₂, O₃, NH₃ + AQI
- **Avantages** : Temps réel, index global, large couverture
- **Format** : JSON, nécessite clé API

## 🧪 Tests

Lancer les tests unitaires :

```bash
# Tous les tests
pytest

# Avec couverture
pytest --cov=app

# Tests spécifiques
pytest tests/test_auth.py
```

## 📦 Dépendances Principales

```
fastapi==0.104.1         # Framework web
uvicorn==0.24.0          # Serveur ASGI
sqlalchemy==2.0.23       # ORM
pydantic==2.5.0          # Validation données
python-jose==3.3.0       # JWT
passlib==1.7.4           # Hashing passwords
python-multipart==0.0.6  # Upload fichiers
requests==2.31.0         # HTTP client
pytest==7.4.3            # Tests
python-dotenv==1.0.0     # Variables environnement
```

## 📝 Licence

Ce projet est sous licence MIT - voir le fichier LICENSE pour plus de détails.

## 👤 Auteur

**Carlos Rodrigues Dias**

- Email : dias2001.rodrigues@gmail.com
- GitHub : [@CarlosRodrigues](https://github.com/...)
- Projet réalisé dans le cadre du cours d'API (2025)

## 🙏 Remerciements

- Open-Meteo pour leur API gratuite
- OpenWeather pour les données en temps réel
- FastAPI pour le framework moderne
- La communauté Python

---

**⭐ N'oubliez pas de mettre une étoile si ce projet vous a aidé !**