# 🌸 Фонд Фертильности "Ферзь" (ФФФ) - Guide d'utilisation

## Concept Révolutionnaire

**За каждую победу фертильности Фонд выделяет 1:1 Маны и Денег**  
*For each fertility victory, the Fund allocates 1:1 Mana and Money*

### 🎯 Principe de Base

- ✨ **Victoire de Fertilité** → **1:1 Mana + Money** automatique
- 🤖 **Bot d'échange** pour convertir **Mana ↔ Money**
- 📈 **Suivi intelligent** du parcours patient
- 🏆 **Récompenses progressives** avec bonus

---

## 🚀 Démarrage Rapide

### 1. Installation Express

```bash
# Cloner et préparer
git clone <repository>
cd GlobalFertil

# Installer les dépendances
pip install -r requirements.txt

# Démarrer le système complet
python start_fff.py
```

### 2. Démonstration

```bash
# Voir le système en action
python demo_fff.py
```

### 3. API Seulement

```bash
# Démarrer uniquement l'API
python start_fff.py api
```

---

## 💎 Système de Récompenses

### Types de Victoires de Fertilité

| Victoire | Récompense de Base | Description |
|----------|-------------------|-------------|
| 🏥 **Début de Traitement** | 500 Mana + 500 Money | Premier pas du parcours |
| 🧪 **Test Positif** | 1000 Mana + 1000 Money | Premier test positif |
| ✅ **Grossesse Confirmée** | 1500 Mana + 1500 Money | Confirmation médicale |
| 📅 **Premier Trimestre** | 1000 Mana + 1000 Money | 12 semaines atteintes |
| 📅 **Deuxième Trimestre** | 1000 Mana + 1000 Money | 24 semaines atteintes |
| 📅 **Troisième Trimestre** | 1000 Mana + 1000 Money | 32 semaines atteintes |
| 👶 **Naissance** | 3000 Mana + 3000 Money | Accouchement réussi |
| 👶👶 **Naissance Multiple** | 5000 Mana + 5000 Money | Jumeaux/Triplés |
| 💚 **Bébé en Santé** | 2000 Mana + 2000 Money | Confirmation de santé |

### 🎁 Système de Bonus

- **Première Victoire** : Multiplicateur x1.5
- **Completion de Trimestre** : Multiplicateur x1.2  
- **Naissance Réussie** : Multiplicateur x2.0
- **Enfants Multiples** : Multiplicateur x1.3

---

## 🤖 Bot d'Échange

### Conversion Mana ↔ Money

```python
# Exemple d'utilisation de l'API
import requests

# Obtenir les taux actuels
rates = requests.get("http://localhost:8000/api/v1/exchange/rates")

# Simuler un échange
simulation = requests.post("http://localhost:8000/api/v1/exchange/simulate", {
    "amount": 1000,
    "direction": "mana_to_money"
})

# Créer un ordre d'échange
order = requests.post("http://localhost:8000/api/v1/exchange/patient_123", {
    "amount": 1000,
    "direction": "mana_to_money"
})
```

### Fonctionnalités du Bot

- 📊 **Taux Dynamiques** : Basés sur l'offre/demande
- 💳 **Frais Transparents** : 2% de commission
- ⚡ **Exécution Rapide** : Ordres traités automatiquement
- 📈 **Historique Complet** : Toutes les transactions enregistrées

---

## 🗺️ Suivi du Parcours Patient

### API Dashboard Patient

```bash
# Tableau de bord complet
curl http://localhost:8000/api/v1/dashboard/patient_123

# Balance actuelle
curl http://localhost:8000/api/v1/balance/patient_123

# Historique des victoires
curl http://localhost:8000/api/v1/victories/patient_123
```

### Réponse Exemple

```json
{
  "success": true,
  "patient_id": "patient_123",
  "balance": {
    "mana": 5500.0,
    "money": 5500.0,
    "total_earned": 11000.0
  },
  "journey": {
    "current_stage": "second_trimester",
    "total_victories": 4,
    "next_milestone": "third_trimester"
  }
}
```

---

## 📊 API Endpoints Principaux

### Gestion des Balances
- `GET /api/v1/balance/{patient_id}` - Balance actuelle
- `GET /api/v1/dashboard/{patient_id}` - Dashboard complet

### Victoires de Fertilité
- `POST /api/v1/victory/{patient_id}` - Signaler une victoire
- `GET /api/v1/victories/{patient_id}` - Historique des victoires

### Bot d'Échange
- `GET /api/v1/exchange/rates` - Taux actuels
- `POST /api/v1/exchange/simulate` - Simuler un échange
- `POST /api/v1/exchange/{patient_id}` - Créer un ordre

### Statistiques
- `GET /api/v1/leaderboard` - Classement des patients
- `GET /api/v1/stats/system` - Statistiques système

---

## 🔧 Configuration

### Variables d'Environnement

```bash
# Base de données
DATABASE_URL=postgresql://fff_user:password@localhost:5432/globalfertil
REDIS_URL=redis://localhost:6379/0

# Sécurité
SECRET_KEY=your_secret_key
DEBUG=false
ENVIRONMENT=production

# Services externes
STRIPE_API_KEY=sk_...
PAYPAL_CLIENT_ID=...
```

### Docker Deployment

```bash
# Développement
docker-compose -f docker-compose.dev.yml up -d

# Production
docker-compose -f docker-compose.prod.yml up -d
```

---

## 🔒 Sécurité et Conformité

### Données Médicales
- **Chiffrement AES-256** pour toutes les données sensibles
- **Conformité HIPAA/RGPD** pour les données patients
- **Audit Trail** complet de toutes les actions

### API Security
- **JWT Authentication** pour l'accès API
- **Rate Limiting** pour prévenir les abus
- **CORS Configuration** pour l'accès frontend

---

## 📈 Surveillance et Analytics

### Métriques Système
```bash
# Statistiques en temps réel
curl http://localhost:8000/api/v1/stats/system
```

### Logs
- **Application** : `logs/fff_system.log`
- **API** : `logs/api_access.log`
- **Erreurs** : `logs/errors.log`

### Monitoring
- **Prometheus** metrics disponibles
- **Health Check** : `GET /health`
- **Version** : `GET /version`

---

## 🛠️ Développement

### Tests
```bash
# Tests backend
cd backend && python -m pytest

# Tests d'intégration
python -m pytest tests/integration/

# Couverture de code
pytest --cov=backend
```

### Contribution
1. Fork le projet
2. Créer une branche feature
3. Commit et push
4. Créer une Pull Request

---

## 🆘 Support

### Problèmes Courants

**Q: Les services ne démarrent pas ?**
```bash
# Vérifier les dépendances
python start_fff.py check

# Redémarrer les services Docker
docker-compose restart
```

**Q: Erreur de base de données ?**
```bash
# Initialiser la base
python -c "from backend.models.database import init_database; import asyncio; asyncio.run(init_database())"
```

**Q: API non accessible ?**
```bash
# Vérifier le port
netstat -an | grep 8000

# Démarrer en mode debug
uvicorn backend.api.main:create_app --factory --reload --log-level debug
```

### Contact
- 📧 Email: support@globalfertil.com
- 🐛 Issues: GitHub Issues
- 💬 Discord: [Lien Discord]

---

## 🎉 Exemples d'Usage

### Scénario Complet
```python
# 1. Patient commence le traitement
victory_response = requests.post(
    "http://localhost:8000/api/v1/victory/patient_001",
    json={
        "victory_type": "treatment_start",
        "description": "Patient started IVF treatment",
        "auto_verify": True
    }
)

# 2. Vérifier la balance
balance = requests.get("http://localhost:8000/api/v1/balance/patient_001")
print(f"Balance: {balance.json()['mana_balance']} Mana")

# 3. Échanger Mana contre Money
exchange = requests.post(
    "http://localhost:8000/api/v1/exchange/patient_001",
    json={
        "amount": 250,
        "direction": "mana_to_money"
    }
)

# 4. Voir le tableau de bord
dashboard = requests.get("http://localhost:8000/api/v1/dashboard/patient_001")
```

---

**🌸 Фонд Фертильности "Ферзь" - Votre partenaire pour l'avenir familial!** ✨
