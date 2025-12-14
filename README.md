# 🖥️ Test Environment Manager

Système automatisé de gestion d'environnements de tests avec monitoring H24.

## 🚀 Installation
```bash
# Installer les dépendances
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Initialiser avec des données
python3 init_demo.py

# Lancer l'API
python3 run.py

# Lancer le dashboard (nouveau terminal)
streamlit run dashboard/streamlit_app.py
```

## ✨ Fonctionnalités

- ✅ Gestion des demandes (refresh, habilitations)
- ✅ Monitoring H24 des environnements
- ✅ Processus robotisés
- ✅ Génération de KPI
- ✅ Dashboard interactif

## 📊 Endpoints API

- `GET /api/requests` - Liste des demandes
- `GET /api/environments` - Liste des environnements
- `GET /api/kpi/summary` - Résumé des KPI

