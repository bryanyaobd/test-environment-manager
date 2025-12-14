from flask import Blueprint, request, jsonify, send_file
from datetime import datetime
from app.database import db
from app.models import Request as RequestModel, Environment, TestCampaign, ActivityLog
import os

api = Blueprint('api', __name__, url_prefix='/api')

# ==================== REQUESTS (Demandes) ====================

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

# ==================== ENVIRONMENTS ====================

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

@api.route('/environments/<int:env_id>/refresh', methods=['POST'])
def refresh_environment(env_id):
    """Déclenche un refresh d'environnement"""
    env = Environment.query.get_or_404(env_id)
    env.last_refresh = datetime.utcnow()
    env.status = 'maintenance'
    db.session.commit()
    
    log = ActivityLog(
        action='refresh_environment',
        entity_type='environment',
        entity_id=env.id,
        user='system',
        details=f"Refresh lancé pour {env.name}"
    )
    db.session.add(log)
    db.session.commit()
    
    return jsonify({
        'message': f'Refresh started for {env.name}',
        'environment': env.to_dict()
    }), 200

# ==================== CAMPAIGNS ====================

@api.route('/campaigns', methods=['GET'])
def get_campaigns():
    campaigns = TestCampaign.query.order_by(TestCampaign.created_at.desc()).all()
    return jsonify([c.to_dict() for c in campaigns]), 200

# ==================== KPI & STATISTICS ====================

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
    }), 200

@api.route('/kpi/generate-excel', methods=['POST'])
def generate_excel_report():
    """Génère un rapport Excel complet"""
    try:
        from reports.kpi_generator import KPIGenerator
        from flask import current_app
        
        generator = KPIGenerator(current_app._get_current_object())
        
        # Générer le rapport avec timestamp
        filename = f"kpi_report_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.xlsx"
        filepath = os.path.join('reports', filename)
        
        result = generator.generate_full_report(output_file=filepath, period_days=30)
        
        if result and os.path.exists(filepath):
            return jsonify({
                'success': True,
                'filename': filename,
                'filepath': filepath,
                'message': 'Rapport généré avec succès'
            }), 200
        else:
            return jsonify({
                'success': False, 
                'message': 'Erreur lors de la génération du rapport'
            }), 500
            
    except Exception as e:
        return jsonify({
            'success': False, 
            'message': f'Erreur: {str(e)}'
        }), 500

@api.route('/kpi/download-excel/<filename>', methods=['GET'])
def download_excel_report(filename):
    """Télécharge un rapport Excel"""
    try:
        filepath = os.path.join('reports', filename)
        
        if os.path.exists(filepath):
            return send_file(
                filepath,
                mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                as_attachment=True,
                download_name=filename
            )
        else:
            return jsonify({'success': False, 'message': 'Fichier non trouvé'}), 404
            
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500