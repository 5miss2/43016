from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from config import config

db = SQLAlchemy()
migrate = Migrate()
jwt = JWTManager()

def create_app(config_name='default'):
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    CORS(app)
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    
    from models import User, Prize, LotteryRule, UserParticipation, WinningRecord, RedemptionRecord
    
    with app.app_context():
        db.create_all()
    
    from blueprints.auth import auth_bp
    from blueprints.prizes import prizes_bp
    from blueprints.rules import rules_bp
    from blueprints.lottery import lottery_bp
    from blueprints.records import records_bp
    from blueprints.statistics import statistics_bp
    
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(prizes_bp, url_prefix='/api/prizes')
    app.register_blueprint(rules_bp, url_prefix='/api/rules')
    app.register_blueprint(lottery_bp, url_prefix='/api/lottery')
    app.register_blueprint(records_bp, url_prefix='/api/records')
    app.register_blueprint(statistics_bp, url_prefix='/api/statistics')
    
    @app.route('/')
    def index():
        return {'message': '抽奖活动系统 API', 'version': '1.0.0'}
    
    return app

if __name__ == '__main__':
    app = create_app('development')
    app.run(debug=True, host='0.0.0.0', port=5000)
