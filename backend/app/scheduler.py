from apscheduler.schedulers.background import BackgroundScheduler
from . import db
from .models import Child, Settlement
from datetime import datetime, timedelta

def run_monthly_settlement(manual=False):
    from flask import current_app
    # We need app context since this runs in a thread
    # If manual, we are already in context usually, but scheduler needs it.
    
    # Calculate last month string
    today = datetime.now()
    if manual:
        # If manual, maybe settle current state as "Special Settlement" or settle last month if missed?
        # Requirement: "Manual trigger". Let's assume it settles *current* balance immediately.
        month_str = today.strftime('%Y-%m')
    else:
        # If auto (1st of month), we settle previous month
        last_month = today.replace(day=1) - timedelta(days=1)
        month_str = last_month.strftime('%Y-%m')

    # Note: If called from route, we might not have the app context issue if using current_app directly.
    # But if called from scheduler, we need to push context if not provided.
    # However, `init_scheduler` passes app.
    
    print(f"Running settlement for {month_str}...")
    
    try:
        children = Child.query.all()
        for child in children:
            if child.balance == 0:
                continue
                
            total = child.balance
            amount = float(total) * 1.0 # 1 point = 1 RMB
            
            settlement = Settlement(
                child_id=child.id,
                month=month_str,
                total_points=total,
                cash_amount=amount
            )
            db.session.add(settlement)
            
            # Reset balance
            child.balance = 0
            
        db.session.commit()
        print("Settlement completed.")
    except Exception as e:
        print(f"Settlement failed: {e}")
        db.session.rollback()

def init_scheduler(app):
    scheduler = BackgroundScheduler()
    
    # Run at 00:00 on day 1 of every month
    scheduler.add_job(
        func=run_monthly_settlement, 
        trigger='cron', 
        day=1, 
        hour=0, 
        minute=0,
        args=[] # We need to ensure context is handled. 
                # Flask-APScheduler usually handles this better, but raw APScheduler needs `with app.app_context():`
    )
    
    # Wrap the job function to ensure app context
    original_func = run_monthly_settlement
    def context_wrapper(manual=False):
        with app.app_context():
            original_func(manual)
            
    # Re-add with wrapper
    scheduler.remove_all_jobs()
    scheduler.add_job(
        func=context_wrapper, 
        trigger='cron', 
        day=1, 
        hour=0, 
        minute=0
    )
    
    scheduler.start()
    
    # Monkey patch for manual call to use app context if needed, 
    # though manual call from route already has context.
    # The route calls `run_monthly_settlement` directly.
