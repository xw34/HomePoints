from app import create_app, db
from app.models import User, Child, Rule, ScoreRecord, SystemLog, Settlement

app = create_app()

def reset_db():
    with app.app_context():
        print("Starting database cleanup for production...")
        
        # 1. Clear operational records
        print("Deleting Score Records...")
        try:
            db.session.query(ScoreRecord).delete()
        except Exception as e:
            print(f"Error clearing ScoreRecord: {e}")

        print("Deleting Settlements...")
        try:
            db.session.query(Settlement).delete()
        except Exception as e:
            print(f"Error clearing Settlement: {e}")

        print("Deleting System Logs...")
        try:
            db.session.query(SystemLog).delete()
        except Exception as e:
            print(f"Error clearing SystemLog: {e}")

        # 2. Clear Child profiles
        print("Deleting Child Profiles...")
        try:
            db.session.query(Child).delete()
        except Exception as e:
            print(f"Error clearing Child: {e}")

        # 3. Clear Users (except admin)
        print("Deleting Users (except admin)...")
        try:
            # Assuming admin username is 'admin'
            db.session.query(User).filter(User.username != 'admin').delete()
        except Exception as e:
            print(f"Error clearing User: {e}")

        # 4. Clear Rules (Optional, but user said 'Clear existing data')
        print("Deleting Rules...")
        try:
            db.session.query(Rule).delete()
        except Exception as e:
            print(f"Error clearing Rule: {e}")

        db.session.commit()
        print("Database cleanup complete. Admin user preserved.")

if __name__ == '__main__':
    reset_db()
