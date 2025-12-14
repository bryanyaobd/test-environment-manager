from flask import Flask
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
    app.run(debug=True, host='0.0.0.0', port=5000)