import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///database.db'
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
    LOG_FILE = 'logs/app.log'
