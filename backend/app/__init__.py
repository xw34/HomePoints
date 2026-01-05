from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from config import Config

db = SQLAlchemy()

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    CORS(app)

    with app.app_context():
        from . import models
        db.create_all()
        
        # Initialize default data if empty
        if not models.User.query.first():
            print("Initializing default data...")
            # Create Parent
            parent = models.User(username='admin', password='123', role='parent')
            db.session.add(parent)
            
            # Create Children
            child1_user = models.User(username='child1', password='123', role='child')
            child2_user = models.User(username='child2', password='123', role='child')
            db.session.add(child1_user)
            db.session.add(child2_user)
            db.session.commit()
            
            child1_profile = models.Child(user_id=child1_user.id, name='宝贝A')
            child2_profile = models.Child(user_id=child2_user.id, name='宝贝B')
            db.session.add(child1_profile)
            db.session.add(child2_profile)
            
            # Default Rules
            rules = [
                models.Rule(content='未穿拖鞋', points=-5, type='punishment'),
                models.Rule(content='多次提醒未改', points=-5, type='punishment'),
                models.Rule(content='做家务', points=5, type='reward')
            ]
            for r in rules:
                db.session.add(r)
                
            db.session.commit()
            print("Default data initialized.")

    from .routes import main_bp
    app.register_blueprint(main_bp)

    from .scheduler import init_scheduler
    init_scheduler(app)

    return app
