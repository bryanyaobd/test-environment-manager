from datetime import datetime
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
        }