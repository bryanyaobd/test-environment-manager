"""
Script magique qui crée TOUS les fichiers du projet d'un coup
"""
import os

def create_file(filepath, content):
    """Crée un fichier avec son contenu"""
    os.makedirs(os.path.dirname(filepath) if os.path.dirname(filepath) else '.', exist_ok=True)
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"✅ {filepath}")

def create_all_files():
    print("🚀 CRÉATION DE TOUS LES FICHIERS DU PROJET...\n")
    
    # Structure des dossiers
    dirs = ['app', 'automation', 'dashboard', 'reports', 'reports/templates', 
            'data', 'logs', 'tests', 'docs', 'docs/screenshots']
    for d in dirs:
        os.makedirs(d, exist_ok=True)
    
    files = {}
    
    # requirements.txt
    files['requirements.txt'] = """flask==3.0.0
flask-cors==4.0.0
flask-sqlalchemy==3.1.1
sqlalchemy==2.0.23
apscheduler==3.10.4
requests==2.31.0
pandas==2.1.4
openpyxl==3.1.2
matplotlib==3.8.2
seaborn==0.13.0
streamlit==1.29.0
plotly==5.18.0
python-dotenv==1.0.0
pytz==2023.3
pytest==7.4.3
pytest-cov==4.1.0
python-json-logger==2.0.7"""

    # .gitignore
    files['.gitignore'] = """__pycache__/
*.py[cod]
*$py.class
*.so
.Python
venv/
env/
ENV/
.venv
.vscode/
.idea/
*.swp
*.swo
*~
*.db
*.sqlite
*.sqlite3
data/*.db
logs/
*.log
reports/*.xlsx
reports/*.csv
.DS_Store
Thumbs.db
.env
.env.local
.pytest_cache/
.coverage
htmlcov/
build/
dist/
*.egg-info/"""

    # config.py
    files['config.py'] = """import os
from datetime import timedelta

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///data/database.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    MONITORING_INTERVAL = 300
    HEALTH_CHECK_TIMEOUT = 10
    ALERT_EMAIL = os.environ.get('ALERT_EMAIL') or 'admin@example.com'
    AVAILABILITY_THRESHOLD = 95.0
    AUTO_REFRESH_ENABLED = True
    BACKUP_BEFORE_REFRESH = True
    KPI_GENERATION_SCHEDULE = '0 8 * * *'
    KPI_RETENTION_DAYS = 90
    API_RATE_LIMIT = '100 per hour'
    LOG_LEVEL = os.environ.get('LOG_LEVEL') or 'INFO'
    LOG_FILE = 'logs/app.log'"""

    # app/__init__.py
    files['app/__init__.py'] = '''"""Module principal de l'application"""

__version__ = "1.0.0"
__author__ = "Candidat SG"'''

    # app/database.py
    files['app/database.py'] = """from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

def init_db(app):
    db.init_app(app)
    with app.app_context():
        db.create_all()
        print("✅ Database initialized successfully!")

def reset_db(app):
    with app.app_context():
        db.drop_all()
        db.create_all()
        print("✅ Database reset completed!")"""

    # app/models.py
    files['app/models.py'] = """from datetime import datetime
from app.database import db

class Request(db.Model):
    __tablename__ = 'requests'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    request_type = db.Column(db.String(50), nullable=False)
    priority = db.Column(db.String(20), default='medium')
    status = db.Column(db.String(20), default='pending')
    environment_id = db.Column(db.Integer, db.ForeignKey('environments.id'))
    requester = db.Column(db.String(100))
    assigned_to = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    resolved_at = db.Column(db.DateTime)
    environment = db.relationship('Environment', backref='requests')
    
    def to_dict(self):
        return {
            'id': self.id, 'title': self.title, 'description': self.description,
            'request_type': self.request_type, 'priority': self.priority, 'status': self.status,
            'environment_id': self.environment_id, 'requester': self.requester,
            'assigned_to': self.assigned_to,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'resolved_at': self.resolved_at.isoformat() if self.resolved_at else None
        }

class Environment(db.Model):
    __tablename__ = 'environments'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    env_type = db.Column(db.String(50))
    url = db.Column(db.String(255))
    status = db.Column(db.String(20), default='active')
    availability = db.Column(db.Float, default=100.0)
    last_refresh = db.Column(db.DateTime)
    next_scheduled_refresh = db.Column(db.DateTime)
    is_available = db.Column(db.Boolean, default=True)
    last_check = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id, 'name': self.name, 'env_type': self.env_type,
            'url': self.url, 'status': self.status, 'availability': self.availability,
            'last_refresh': self.last_refresh.isoformat() if self.last_refresh else None,
            'next_scheduled_refresh': self.next_scheduled_refresh.isoformat() if self.next_scheduled_refresh else None,
            'is_available': self.is_available,
            'last_check': self.last_check.isoformat() if self.last_check else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class TestCampaign(db.Model):
    __tablename__ = 'test_campaigns'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    environment_id = db.Column(db.Integer, db.ForeignKey('environments.id'))
    status = db.Column(db.String(20), default='planned')
    total_tests = db.Column(db.Integer, default=0)
    passed_tests = db.Column(db.Integer, default=0)
    failed_tests = db.Column(db.Integer, default=0)
    start_time = db.Column(db.DateTime)
    end_time = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    environment = db.relationship('Environment', backref='campaigns')
    
    @property
    def success_rate(self):
        if self.total_tests > 0:
            return (self.passed_tests / self.total_tests) * 100
        return 0
    
    def to_dict(self):
        return {
            'id': self.id, 'name': self.name, 'description': self.description,
            'environment_id': self.environment_id, 'status': self.status,
            'total_tests': self.total_tests, 'passed_tests': self.passed_tests,
            'failed_tests': self.failed_tests, 'success_rate': self.success_rate,
            'start_time': self.start_time.isoformat() if self.start_time else None,
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class ActivityLog(db.Model):
    __tablename__ = 'activity_logs'
    id = db.Column(db.Integer, primary_key=True)
    action = db.Column(db.String(100), nullable=False)
    entity_type = db.Column(db.String(50))
    entity_id = db.Column(db.Integer)
    user = db.Column(db.String(100))
    details = db.Column(db.Text)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id, 'action': self.action, 'entity_type': self.entity_type,
            'entity_id': self.entity_id, 'user': self.user, 'details': self.details,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None
        }"""

    # app/routes.py - PARTIE 1
    files['app/routes.py'] = """from flask import Blueprint, request, jsonify
from datetime import datetime
from app.database import db
from app.models import Request as RequestModel, Environment, TestCampaign, ActivityLog

api = Blueprint('api', __name__, url_prefix='/api')

@api.route('/requests', methods=['GET'])
def get_requests():
    status = request.args.get('status')
    priority = request.args.get('priority')
    query = RequestModel.query
    if status:
        query = query.filter_by(status=status)
    if priority:
        query = query.filter_by(priority=priority)
    requests_list = query.order_by(RequestModel.created_at.desc()).all()
    return jsonify([r.to_dict() for r in requests_list]), 200

@api.route('/requests/<int:req_id>', methods=['GET'])
def get_request(req_id):
    req = RequestModel.query.get_or_404(req_id)
    return jsonify(req.to_dict()), 200

@api.route('/requests', methods=['POST'])
def create_request():
    data = request.get_json()
    new_request = RequestModel(
        title=data.get('title'), description=data.get('description'),
        request_type=data.get('request_type'), priority=data.get('priority', 'medium'),
        environment_id=data.get('environment_id'), requester=data.get('requester')
    )
    db.session.add(new_request)
    db.session.commit()
    log = ActivityLog(action='create_request', entity_type='request',
                     entity_id=new_request.id, user=data.get('requester'),
                     details=f"Nouvelle demande: {new_request.title}")
    db.session.add(log)
    db.session.commit()
    return jsonify(new_request.to_dict()), 201

@api.route('/requests/<int:req_id>', methods=['PUT'])
def update_request(req_id):
    req = RequestModel.query.get_or_404(req_id)
    data = request.get_json()
    if 'status' in data:
        req.status = data['status']
        if data['status'] == 'resolved':
            req.resolved_at = datetime.utcnow()
    if 'assigned_to' in data:
        req.assigned_to = data['assigned_to']
    if 'priority' in data:
        req.priority = data['priority']
    req.updated_at = datetime.utcnow()
    db.session.commit()
    return jsonify(req.to_dict()), 200

@api.route('/environments', methods=['GET'])
def get_environments():
    status = request.args.get('status')
    query = Environment.query
    if status:
        query = query.filter_by(status=status)
    environments = query.all()
    return jsonify([e.to_dict() for e in environments]), 200

@api.route('/environments/<int:env_id>', methods=['GET'])
def get_environment(env_id):
    env = Environment.query.get_or_404(env_id)
    return jsonify(env.to_dict()), 200

@api.route('/environments', methods=['POST'])
def create_environment():
    data = request.get_json()
    new_env = Environment(name=data.get('name'), env_type=data.get('env_type'),
                         url=data.get('url'), status=data.get('status', 'active'))
    db.session.add(new_env)
    db.session.commit()
    return jsonify(new_env.to_dict()), 201

@api.route('/campaigns', methods=['GET'])
def get_campaigns():
    campaigns = TestCampaign.query.order_by(TestCampaign.created_at.desc()).all()
    return jsonify([c.to_dict() for c in campaigns]), 200

@api.route('/kpi/summary', methods=['GET'])
def get_kpi_summary():
    total_requests = RequestModel.query.count()
    pending_requests = RequestModel.query.filter_by(status='pending').count()
    resolved_requests = RequestModel.query.filter_by(status='resolved').count()
    total_environments = Environment.query.count()
    active_environments = Environment.query.filter_by(status='active').count()
    resolved = RequestModel.query.filter(RequestModel.resolved_at.isnot(None)).all()
    avg_resolution_time = 0
    if resolved:
        times = [(r.resolved_at - r.created_at).total_seconds() / 3600 for r in resolved]
        avg_resolution_time = sum(times) / len(times)
    return jsonify({
        'requests': {'total': total_requests, 'pending': pending_requests, 'resolved': resolved_requests},
        'environments': {'total': total_environments, 'active': active_environments},
        'avg_resolution_time_hours': round(avg_resolution_time, 2)
    }), 200"""

    # run.py
    files['run.py'] = """from flask import Flask
from flask_cors import CORS
from config import Config
from app.database import init_db
from app.routes import api
import logging
import os
from datetime import datetime

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    CORS(app)
    init_db(app)
    app.register_blueprint(api)
    
    @app.route('/')
    def index():
        return {
            'message': 'Test Environment Manager API',
            'version': '1.0.0',
            'endpoints': {
                'requests': '/api/requests',
                'environments': '/api/environments',
                'campaigns': '/api/campaigns',
                'kpi': '/api/kpi/summary'
            }
        }
    
    @app.route('/health')
    def health():
        return {'status': 'healthy', 'timestamp': str(datetime.utcnow())}, 200
    
    return app

if __name__ == '__main__':
    os.makedirs('data', exist_ok=True)
    os.makedirs('logs', exist_ok=True)
    os.makedirs('reports', exist_ok=True)
    app = create_app()
    logger.info("🌐 Starting Flask server on http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)"""

    # init_demo.py
    files['init_demo.py'] = """from datetime import datetime, timedelta
from run import create_app
from app.database import db, reset_db
from app.models import Request, Environment, TestCampaign, ActivityLog
import random

def init_demo_data():
    app = create_app()
    with app.app_context():
        print("🔄 Réinitialisation de la base de données...")
        reset_db(app)
        
        print("🖥️  Création des environnements...")
        environments = [
            Environment(name='DEV-01', env_type='dev', url='http://dev01.sgabs.internal',
                       status='active', availability=99.5, is_available=True,
                       last_refresh=datetime.utcnow() - timedelta(days=7),
                       next_scheduled_refresh=datetime.utcnow() + timedelta(days=7)),
            Environment(name='TEST-UAT', env_type='uat', url='http://uat.sgabs.internal',
                       status='active', availability=98.2, is_available=True),
            Environment(name='PREPROD-01', env_type='preprod', url='http://preprod01.sgabs.internal',
                       status='maintenance', availability=95.0, is_available=False),
            Environment(name='TEST-INT', env_type='test', url='http://integration.sgabs.internal',
                       status='active', availability=99.8, is_available=True)
        ]
        for env in environments:
            db.session.add(env)
        db.session.commit()
        print(f"✅ {len(environments)} environnements créés")
        
        print("📝 Création des demandes...")
        requests_data = [
            Request(title='Refresh environnement DEV-01', description='Mise à jour version 2.3.1',
                   request_type='refresh', priority='high', status='in_progress',
                   environment_id=1, requester='jean.dupont@sg.com', assigned_to='admin@sg.com'),
            Request(title='Nouvelle habilitation utilisateur', description='Accès équipe QA',
                   request_type='habilitation', priority='medium', status='pending',
                   environment_id=2, requester='marie.martin@sg.com'),
            Request(title='Déploiement hotfix critique', description='Correction sécurité',
                   request_type='deployment', priority='critical', status='resolved',
                   environment_id=1, requester='tech.lead@sg.com', assigned_to='admin@sg.com',
                   resolved_at=datetime.utcnow() - timedelta(hours=2))
        ]
        for req in requests_data:
            db.session.add(req)
        db.session.commit()
        print(f"✅ {len(requests_data)} demandes créées")
        
        print("🧪 Création des campagnes...")
        campaigns = [
            TestCampaign(name='Regression Tests Q4 2024', description='Tests trimestriels',
                        environment_id=1, status='completed', total_tests=150,
                        passed_tests=145, failed_tests=5),
            TestCampaign(name='Security Scan', description='Scan mensuel',
                        environment_id=2, status='running', total_tests=80, passed_tests=75)
        ]
        for camp in campaigns:
            db.session.add(camp)
        db.session.commit()
        print(f"✅ {len(campaigns)} campagnes créées")
        
        print("\\n✅ Initialisation terminée!")
        print("\\n🚀 Démarrez avec: python3 run.py\\n")

if __name__ == '__main__':
    init_demo_data()"""

    # dashboard/streamlit_app.py - VERSION SIMPLIFIÉE
    files['dashboard/streamlit_app.py'] = """import streamlit as st
import requests
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Test Environment Manager", page_icon="🖥️", layout="wide")

API_URL = "http://localhost:5000/api"

def fetch_data(endpoint):
    try:
        response = requests.get(f"{API_URL}/{endpoint}")
        return response.json() if response.status_code == 200 else None
    except:
        st.error("Erreur de connexion à l'API")
        return None

st.title("🖥️ Test Environment Manager Dashboard")
st.markdown("---")

with st.sidebar:
    st.header("Navigation")
    page = st.selectbox("Page", ["Vue d'ensemble", "Demandes", "Environnements", "KPI"])
    if st.button("🔄 Rafraîchir"):
        st.rerun()

if page == "Vue d'ensemble":
    st.header("📊 Vue d'ensemble")
    kpi_data = fetch_data("kpi/summary")
    if kpi_data:
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Demandes", kpi_data['requests']['total'])
        with col2:
            st.metric("Résolues", kpi_data['requests']['resolved'])
        with col3:
            st.metric("Environnements Actifs", f"{kpi_data['environments']['active']}/{kpi_data['environments']['total']}")
        with col4:
            st.metric("Temps Moy. Résolution", f"{kpi_data['avg_resolution_time_hours']}h")

elif page == "Demandes":
    st.header("📝 Demandes")
    requests_data = fetch_data("requests")
    if requests_data:
        df = pd.DataFrame(requests_data)
        st.dataframe(df[['id', 'title', 'request_type', 'priority', 'status']], use_container_width=True)

elif page == "Environnements":
    st.header("🖥️ Environnements")
    envs_data = fetch_data("environments")
    if envs_data:
        for env in envs_data:
            col1, col2, col3 = st.columns([3, 1, 1])
            with col1:
                st.markdown(f"### {env['name']} ({env['env_type']})")
            with col2:
                st.metric("Disponibilité", f"{env['availability']:.1f}%")
            with col3:
                st.metric("Statut", env['status'])
            st.markdown("---")

elif page == "KPI":
    st.header("📈 KPI & Rapports")
    kpi_data = fetch_data("kpi/summary")
    if kpi_data:
        st.subheader("Indicateurs")
        col1, col2 = st.columns(2)
        with col1:
            st.info(f"**Demandes**\\nTotal: {kpi_data['requests']['total']}\\nRésolues: {kpi_data['requests']['resolved']}")
        with col2:
            st.info(f"**Environnements**\\nTotal: {kpi_data['environments']['total']}\\nActifs: {kpi_data['environments']['active']}")"""

    # Autres __init__.py
    files['automation/__init__.py'] = '"""Module automatisation"""'
    files['dashboard/__init__.py'] = '"""Module dashboard"""'
    files['reports/__init__.py'] = '"""Module reports"""'
    files['tests/__init__.py'] = '"""Module tests"""'

    # README.md simplifié
    files['README.md'] = """# 🖥️ Test Environment Manager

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

## 🎯 Développé pour

Candidature au poste de **Gestionnaire d'Environnements** chez Société Générale ABS.
"""

    # Créer tous les fichiers
    print("📝 Création des fichiers...")
    for filepath, content in files.items():
        create_file(filepath, content)
    
    print("\n" + "="*70)
    print("✅ TOUS LES FICHIERS ONT ÉTÉ CRÉÉS AVEC SUCCÈS!")
    print("="*70)
    print("\n📋 Prochaines étapes:\n")
    print("1️⃣  python3 -m venv venv")
    print("2️⃣  source venv/bin/activate")
    print("3️⃣  pip install -r requirements.txt")
    print("4️⃣  python3 init_demo.py")
    print("5️⃣  python3 run.py")
    print("\n🎉 Ton projet est prêt!\n")

if __name__ == '__main__':
    create_all_files()
