from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from flask_socketio import SocketIO
from flask_caching import Cache
from flask_wtf.csrf import CSRFProtect
import os

db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
socketio = SocketIO()
cache = Cache()
csrf = CSRFProtect()

def create_app(config_name=None):
    app = Flask(__name__)
    
    # Load configuration
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')
    
    if config_name == 'production':
        from app.config import ProdConfig
        app.config.from_object(ProdConfig)
    elif config_name == 'testing':
        from app.config import TestConfig
        app.config.from_object(TestConfig)
    else:
        from app.config import DevConfig
        app.config.from_object(DevConfig)
    
    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    socketio.init_app(app, cors_allowed_origins="*")
    cache.init_app(app)
    csrf.init_app(app)
    
    # Configure login manager
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'info'
    
    # Register blueprints
    from app.blueprints.auth import bp as auth_bp
    from app.blueprints.feed import bp as feed_bp
    from app.blueprints.messages import bp as messages_bp
    from app.blueprints.api import bp as api_bp
    
    app.register_blueprint(auth_bp, url_prefix='/')
    app.register_blueprint(feed_bp, url_prefix='/')
    app.register_blueprint(messages_bp, url_prefix='/messages')
    app.register_blueprint(api_bp, url_prefix='/api')
    
    # Import models for migration
    from app import models
    
    return app
