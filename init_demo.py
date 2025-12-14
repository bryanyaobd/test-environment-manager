from datetime import datetime, timedelta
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
        
        print("\n✅ Initialisation terminée!")
        print("\n🚀 Démarrez avec: python3 run.py\n")

if __name__ == '__main__':
    init_demo_data()