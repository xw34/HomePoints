from app import create_app, db
from app.models import User, Child, SystemLog

app = create_app()

def init_log_table():
    with app.app_context():
        # Check if table exists (this is a bit hacky but works for simple sqlite)
        inspector = db.inspect(db.engine)
        if 'system_log' not in inspector.get_table_names():
            print("Creating system_log table...")
            SystemLog.__table__.create(db.engine)
            print("system_log table created.")
        else:
            print("system_log table already exists.")

def rename_users():
    with app.app_context():
        # Rename child1 -> xyf
        user1 = User.query.filter_by(username='child1').first()
        if user1:
            print("Renaming child1 to xyf...")
            user1.username = 'xyf'
            if user1.child_profile:
                user1.child_profile.name = 'xyf'
        
        # Rename child2 -> xyh
        user2 = User.query.filter_by(username='child2').first()
        if user2:
            print("Renaming child2 to xyh...")
            user2.username = 'xyh'
            if user2.child_profile:
                user2.child_profile.name = 'xyh'
        
        try:
            db.session.commit()
            print("Users renamed successfully.")
        except Exception as e:
            db.session.rollback()
            print(f"Error renaming users: {e}")

if __name__ == '__main__':
    init_log_table()
    rename_users()
