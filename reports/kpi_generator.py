import pandas as pd
from datetime import datetime, timedelta
from app.database import db
from app.models import Request, Environment, TestCampaign
import logging

logger = logging.getLogger(__name__)

class KPIGenerator:
    def __init__(self, app):
        self.app = app
    
    def generate_full_report(self, output_file='kpi_report.xlsx', period_days=30):
        """Génère un rapport Excel complet"""
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=period_days)
        
        try:
            with self.app.app_context():
                requests = Request.query.filter(Request.created_at >= start_date).all()
                environments = Environment.query.all()
                campaigns = TestCampaign.query.filter(TestCampaign.created_at >= start_date).all()
                
                with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
                    overview_data = {
                        'Indicateur': [
                            'Période du rapport',
                            'Total demandes',
                            'Demandes résolues',
                            'Demandes en attente',
                            'Taux de résolution (%)',
                            'Temps moyen résolution (h)',
                            'Total environnements',
                            'Environnements actifs',
                            'Disponibilité moyenne (%)'
                        ],
                        'Valeur': [
                            f"{start_date.strftime('%Y-%m-%d')} au {end_date.strftime('%Y-%m-%d')}",
                            len(requests),
                            len([r for r in requests if r.status == 'resolved']),
                            len([r for r in requests if r.status == 'pending']),
                            round(len([r for r in requests if r.status == 'resolved']) / len(requests) * 100 if requests else 0, 1),
                            round(sum([(r.resolved_at - r.created_at).total_seconds() / 3600 for r in requests if r.resolved_at]) / len([r for r in requests if r.resolved_at]) if any(r.resolved_at for r in requests) else 0, 2),
                            len(environments),
                            len([e for e in environments if e.status == 'active']),
                            round(sum([e.availability for e in environments]) / len(environments) if environments else 0, 1)
                        ]
                    }
                    df_overview = pd.DataFrame(overview_data)
                    df_overview.to_excel(writer, sheet_name='Vue Ensemble', index=False)
                    
                    requests_data = []
                    for req in requests:
                        resolution_time = None
                        if req.resolved_at:
                            resolution_time = round((req.resolved_at - req.created_at).total_seconds() / 3600, 2)
                        requests_data.append({
                            'ID': req.id,
                            'Titre': req.title,
                            'Type': req.request_type,
                            'Priorité': req.priority,
                            'Statut': req.status,
                            'Demandeur': req.requester,
                            'Assigné à': req.assigned_to,
                            'Date création': req.created_at.strftime('%Y-%m-%d %H:%M'),
                            'Date résolution': req.resolved_at.strftime('%Y-%m-%d %H:%M') if req.resolved_at else '',
                            'Temps résolution (h)': resolution_time
                        })
                    
                    if requests_data:
                        df_requests = pd.DataFrame(requests_data)
                        df_requests.to_excel(writer, sheet_name='Demandes', index=False)
                    
                    envs_data = []
                    for env in environments:
                        envs_data.append({
                            'ID': env.id,
                            'Nom': env.name,
                            'Type': env.env_type,
                            'Statut': env.status,
                            'Disponibilité (%)': round(env.availability, 2),
                            'Disponible': 'Oui' if env.is_available else 'Non',
                            'Dernier refresh': env.last_refresh.strftime('%Y-%m-%d %H:%M') if env.last_refresh else '',
                            'URL': env.url
                        })
                    df_envs = pd.DataFrame(envs_data)
                    df_envs.to_excel(writer, sheet_name='Environnements', index=False)
                    
                    if campaigns:
                        campaigns_data = []
                        for camp in campaigns:
                            campaigns_data.append({
                                'ID': camp.id,
                                'Nom': camp.name,
                                'Statut': camp.status,
                                'Total tests': camp.total_tests,
                                'Tests réussis': camp.passed_tests,
                                'Tests échoués': camp.failed_tests,
                                'Taux succès (%)': round(camp.success_rate, 1),
                                'Date création': camp.created_at.strftime('%Y-%m-%d')
                            })
                        df_camps = pd.DataFrame(campaigns_data)
                        df_camps.to_excel(writer, sheet_name='Campagnes', index=False)
                
                logger.info(f"✅ Rapport Excel généré: {output_file}")
                return output_file
                
        except Exception as e:
            logger.error(f"❌ Erreur génération rapport: {str(e)}")
            return None