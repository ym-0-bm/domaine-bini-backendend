# 🌳 Domaine Bini - API Backend

API REST complète pour la plateforme de gestion écotouristique Domaine Bini (11 sites en Côte d'Ivoire).

## 📋 Table des Matières

- [Fonctionnalités](#fonctionnalités)
- [Stack Technique](#stack-technique)
- [Installation](#installation)
- [Structure du Projet](#structure-du-projet)
- [API Endpoints](#api-endpoints)
- [Tests](#tests)
- [Déploiement](#déploiement)

## ✨ Fonctionnalités

### Must Have (MVP)
- ✅ Authentification JWT (OAuth2)
- ✅ Gestion multisite (11 sites)
- ✅ Réservations en ligne avec créneaux
- ✅ Paiements intégrés (CinetPay + Stripe)
- ✅ QR codes pour validation
- ✅ Dashboard PDG avec KPI
- ✅ Programme de fidélité (points + badges)
- ✅ Notifications (Email/SMS/Push)
- ✅ Visite immersive 360°
- ✅ CRM simplifié
- ✅ Insights IA (recommandations stratégiques)

### Should Have
- Centre d'appel
- Cartographie interactive
- Suivi de parcours GPS
- Formation utilisateurs

### Could Have
- Audio-guides multilingues
- Historique d'appels centralisé
- Rapports exportables
- Résumés automatisés par IA

## 🛠 Stack Technique

- **Framework**: FastAPI 0.109+
- **Base de données**: MongoDB 7.0 (Motor async driver)
- **Authentification**: JWT (python-jose)
- **Validation**: Pydantic v2
- **Paiements**: CinetPay (Mobile Money) + Stripe (Cartes)
- **IA**: Anthropic Claude / OpenAI
- **Conteneurisation**: Docker + Docker Compose
- **Reverse Proxy**: Nginx
- **Monitoring**: Sentry (optionnel)

## 🚀 Installation

### Prérequis
- Python 3.11+
- MongoDB 7.0+
- Docker & Docker Compose (optionnel)

### Installation Locale

```bash
# Cloner le repo
git clone https://github.com/votre-org/domaine-bini-api.git
cd domaine-bini-api

# Créer un environnement virtuel
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate  # Windows

# Installer les dépendances
pip install -r requirements.txt

# Configurer les variables d'environnement
cp .env.example .env
# Éditer .env avec vos clés API

# Démarrer MongoDB (si local)
mongod --dbpath ./data/db

# Lancer l'API
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Installation avec Docker

```bash
# Démarrer tous les services
docker-compose up -d

# Vérifier les logs
docker-compose logs -f api

# Arrêter les services
docker-compose down
```

L'API sera disponible sur `http://localhost:8000`
- Documentation interactive: `http://localhost:8000/docs`
- MongoDB Express: `http://localhost:8081`

## 📁 Structure du Projet

```
domaine-bini-api/
├── main.py                 # Point d'entrée FastAPI
├── database.py             # Configuration MongoDB
├── requirements.txt        # Dépendances Python
├── .env.example           # Template variables d'environnement
├── Dockerfile             # Image Docker
├── docker-compose.yml     # Orchestration services
├── nginx.conf             # Configuration reverse proxy
├── init-mongo.js          # Script init MongoDB
│
├── models/
│   └── schemas.py         # Modèles Pydantic
│
├── routers/
│   ├── auth.py            # Authentification & JWT
│   ├── sites.py           # Gestion sites touristiques
│   ├── reservations.py    # Réservations & créneaux
│   ├── payments.py        # Paiements (CinetPay/Stripe)
│   ├── clients.py         # Gestion clients & CRM
│   ├── activities.py      # Activités par site
│   ├── multimedia.py      # Contenu 360° & médias
│   ├── loyalty.py         # Programme fidélité
│   ├── notifications.py   # Notifications multicanal
│   └── dashboard.py       # Dashboard PDG + IA
│
└── tests/
    ├── test_auth.py
    ├── test_reservations.py
    └── test_payments.py
```

## 🔌 API Endpoints

### Authentification
```
POST   /api/v1/auth/register         - Inscription
POST   /api/v1/auth/login            - Connexion (JWT)
POST   /api/v1/auth/refresh          - Rafraîchir token
GET    /api/v1/auth/me               - Profil utilisateur
```

### Sites
```
GET    /api/v1/sites                 - Liste sites
GET    /api/v1/sites/{id}            - Détail site
POST   /api/v1/sites                 - Créer site (Admin)
PUT    /api/v1/sites/{id}            - Modifier site
GET    /api/v1/sites/{id}/creneaux   - Créneaux disponibles
GET    /api/v1/sites/{id}/disponibilites - Vérifier dispo
```

### Réservations
```
POST   /api/v1/reservations          - Créer réservation
GET    /api/v1/reservations          - Mes réservations
GET    /api/v1/reservations/{id}     - Détail réservation
PUT    /api/v1/reservations/{id}/cancel - Annuler
POST   /api/v1/reservations/{id}/validate-qr - Valider QR code
```

### Paiements
```
POST   /api/v1/payments              - Initier paiement
GET    /api/v1/payments              - Historique paiements
GET    /api/v1/payments/{id}         - Détail paiement
POST   /api/v1/payments/webhook/cinetpay - Webhook CinetPay
GET    /api/v1/payments/{id}/facture - Télécharger facture
```

### Clients
```
POST   /api/v1/clients/register      - Inscription client
GET    /api/v1/clients/me            - Mon profil
PUT    /api/v1/clients/me            - Modifier profil
GET    /api/v1/clients/me/historique - Historique visites
GET    /api/v1/clients/me/reservations - Mes réservations
```

### Fidélité
```
GET    /api/v1/loyalty/me            - Mes points
GET    /api/v1/loyalty/badges        - Badges disponibles
GET    /api/v1/loyalty/me/badges     - Mes badges
POST   /api/v1/loyalty/redeem        - Échanger points
```

### Dashboard PDG
```
GET    /api/v1/dashboard/global      - KPI globaux
GET    /api/v1/dashboard/comparaison-sites - Comparer sites
GET    /api/v1/dashboard/tendances   - Analyser tendances
GET    /api/v1/dashboard/insights-ia - Recommandations IA
GET    /api/v1/dashboard/alertes     - Alertes proactives
GET    /api/v1/dashboard/export      - Exporter rapport
```

### Multimédia
```
GET    /api/v1/multimedia            - Liste contenus
POST   /api/v1/multimedia            - Uploader contenu
GET    /api/v1/multimedia/sites/{id}/visite-360 - Visite immersive
```

## 🧪 Tests

```bash
# Installer les dépendances de test
pip install pytest pytest-asyncio

# Lancer tous les tests
pytest

# Tests avec couverture
pytest --cov=. --cov-report=html

# Test d'un module spécifique
pytest tests/test_reservations.py -v
```

## 🚢 Déploiement

### Variables d'environnement Production

Assurez-vous de configurer toutes les variables dans `.env`:
- Clés API (CinetPay, Stripe, IA)
- Credentials MongoDB
- Secret JWT robuste
- URLs de production

### Déploiement sur VPS (OVH/DigitalOcean)

```bash
# Sur le serveur
git clone https://github.com/votre-org/domaine-bini-api.git
cd domaine-bini-api

# Configurer .env avec les vraies clés
nano .env

# Lancer avec Docker
docker-compose -f docker-compose.prod.yml up -d

# Configurer Let's Encrypt pour HTTPS
sudo certbot --nginx -d api.domainebini.ci
```

### Monitoring & Logs

```bash
# Voir les logs en temps réel
docker-compose logs -f api

# Surveiller les ressources
docker stats

# Accéder au conteneur
docker exec -it domaine_bini_api bash
```

## 📊 Règles de Gestion Implémentées

- **RG01-RG02**: Gestion hiérarchique des sites et utilisateurs
- **RG03-RG04**: Réservations avec vérification capacité et deadline
- **RG05**: Paiement obligatoire avant confirmation
- **RG06**: Tarification dynamique avec activités
- **RG07**: Contenu multimédia multilingue
- **RG08**: Programme fidélité automatisé
- **RG09**: Facturation automatique post-paiement
- **RG11**: Historique immuable des visites
- **RG13**: Notifications automatiques multicanal
- **RG16**: Contraintes temporelles strictes

## 🔐 Sécurité

- ✅ JWT avec refresh tokens
- ✅ Passwords hashés (bcrypt)
- ✅ Validation Pydantic sur tous les inputs
- ✅ CORS configuré
- ✅ Rate limiting (à implémenter)
- ✅ HTTPS obligatoire en production
- ✅ Webhook signatures vérifiées

## 🤝 Contribution

1. Fork le projet
2. Créer une branche (`git checkout -b feature/AmazingFeature`)
3. Commit (`git commit -m 'Add AmazingFeature'`)
4. Push (`git push origin feature/AmazingFeature`)
5. Ouvrir une Pull Request

## 📄 Licence

Ce projet est sous licence MIT.

## 👥 Équipe

- Chef de Projet: [Nom]
- Backend Developer: [Nom]
- DevOps: [Nom]

## 📞 Support

- Email: support@domainebini.ci
- Documentation: https://docs.domainebini.ci
- Issues: https://github.com/votre-org/domaine-bini-api/issues

---

**Développé avec ❤️ pour l'écotourisme en Côte d'Ivoire 🇨🇮**