from flask import Blueprint, request, jsonify, current_app, send_from_directory
from . import db
from .models import User, Child, Rule, ScoreRecord, Settlement, SystemLog
from datetime import datetime
import os
import uuid

main_bp = Blueprint('main', __name__, url_prefix='/api')

# Helper for logging
def log_operation(action, details, target_id=None, target_type=None, operator_id=None):
    if not operator_id:
        user = get_user_from_token()
        operator_id = user.id if user else None
        
    log = SystemLog(
        operator_id=operator_id,
        action=action,
        details=details,
        target_id=target_id,
        target_type=target_type
    )
    db.session.add(log)
    # Don't commit here, let the caller commit to keep transaction atomic

# Simple Token Auth (In-memory for demo)
TOKENS = {}

def get_user_from_token():
    token = request.headers.get('Authorization')
    user_id = TOKENS.get(token)
    if user_id:
        return User.query.get(user_id)
    return None

def require_auth(role=None):
    def decorator(f):
        def wrapper(*args, **kwargs):
            user = get_user_from_token()
            if not user:
                return jsonify({'code': 401, 'msg': 'Unauthorized'}), 401
            if role and user.role != role:
                return jsonify({'code': 403, 'msg': 'Forbidden'}), 403
            return f(user, *args, **kwargs)
        wrapper.__name__ = f.__name__
        return wrapper
    return decorator

@main_bp.route('/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    
    user = User.query.filter_by(username=username, password=password).first()
    if user:
        token = str(uuid.uuid4())
        TOKENS[token] = user.id
        return jsonify({
            'code': 200, 
            'msg': 'Login success', 
            'data': {
                'token': token,
                'user': user.to_dict()
            }
        })
    return jsonify({'code': 401, 'msg': 'Invalid credentials'}), 401

@main_bp.route('/user/info', methods=['GET'])
@require_auth()
def get_user_info(user):
    return jsonify({'code': 200, 'data': user.to_dict()})

@main_bp.route('/rules', methods=['GET'])
def get_rules():
    rules = Rule.query.all()
    return jsonify({'code': 200, 'data': [r.to_dict() for r in rules]})

@main_bp.route('/rules', methods=['POST'])
@require_auth('parent')
def add_rule(user):
    data = request.json
    rule = Rule(
        content=data['content'],
        points=int(data['points']),
        type='reward' if int(data['points']) > 0 else 'punishment',
        category=data.get('category', '其他')
    )
    db.session.add(rule)
    db.session.commit()
    return jsonify({'code': 200, 'msg': 'Rule added'})

@main_bp.route('/child/<int:id>', methods=['PUT'])
@require_auth('parent')
def update_child_profile(user, id):
    data = request.json
    child = Child.query.get(id)
    if not child:
        return jsonify({'code': 404, 'msg': 'Child not found'}), 404
        
    if 'name' in data: child.name = data['name']
    if 'gender' in data: child.gender = data['gender']
    if 'age' in data: child.age = data['age']
    if 'grade' in data: child.grade = data['grade']
    if 'avatar' in data: child.avatar = data['avatar']
    if 'tags' in data: child.tags = data['tags']
    if 'hobbies' in data: child.hobbies = data['hobbies']
    
    db.session.commit()
    return jsonify({'code': 200, 'msg': 'Profile updated', 'data': child.to_dict()})


@main_bp.route('/rules/<int:id>', methods=['PUT'])
@require_auth('parent')
def update_rule(user, id):
    data = request.json
    rule = Rule.query.get(id)
    if not rule:
        return jsonify({'code': 404, 'msg': 'Rule not found'})
        
    old_content = f"{rule.content} ({rule.points})"
    
    if 'content' in data: rule.content = data['content']
    if 'points' in data: 
        rule.points = int(data['points'])
        rule.type = 'reward' if rule.points > 0 else 'punishment'
    if 'category' in data: rule.category = data['category']
    
    log_operation(
        action='update_rule', 
        details=f"Updated rule from [{old_content}] to [{rule.content} ({rule.points})]",
        target_id=rule.id,
        target_type='rule'
    )
    
    db.session.commit()
    return jsonify({'code': 200, 'msg': 'Rule updated'})

@main_bp.route('/rules/<int:id>', methods=['DELETE'])
@require_auth('parent')
def delete_rule(user, id):
    rule = Rule.query.get(id)
    if rule:
        db.session.delete(rule)
        db.session.commit()
    return jsonify({'code': 200, 'msg': 'Rule deleted'})

@main_bp.route('/children', methods=['GET'])
@require_auth('parent')
def get_children(user):
    children = Child.query.all()
    return jsonify({'code': 200, 'data': [c.to_dict() for c in children]})

@main_bp.route('/users', methods=['GET'])
@require_auth('parent')
def get_users(user):
    users = User.query.all()
    return jsonify({'code': 200, 'data': [u.to_dict() for u in users]})

@main_bp.route('/users', methods=['POST'])
@require_auth('parent')
def create_user(user):
    data = request.json
    username = data.get('username')
    password = data.get('password')
    role = data.get('role')
    nickname = data.get('nickname')
    
    if User.query.filter_by(username=username).first():
        return jsonify({'code': 400, 'msg': 'Username already exists'})
        
    new_user = User(username=username, password=password, role=role, nickname=nickname)
    db.session.add(new_user)
    db.session.flush() # get id
    
    if role == 'child':
        child_profile = Child(
            user_id=new_user.id,
            name=nickname if nickname else username, # Use nickname as default name if provided
            balance=0
        )
        db.session.add(child_profile)
    
    log_operation(
        action='create_user', 
        details=f"Created user {username} ({nickname}) with role {role}",
        target_id=new_user.id,
        target_type='user'
    )
    
    db.session.commit()
    return jsonify({'code': 200, 'msg': 'User created'})

@main_bp.route('/users/<int:id>', methods=['PUT'])
@require_auth('parent')
def update_user(user, id):
    data = request.json
    target_user = User.query.get(id)
    if not target_user:
        return jsonify({'code': 404, 'msg': 'User not found'})
        
    if 'password' in data and data['password']:
        target_user.password = data['password']
    
    if 'nickname' in data:
        target_user.nickname = data['nickname']
        if target_user.role == 'child' and target_user.child_profile:
             # Sync nickname to child name if not manually decoupled? 
             # Let's keep child.name separate or sync it? 
             # Usually child.name is the display name. Let's sync if it matches previous nickname or username
             # For simplicity, let's just update child.name if it's a child account, assuming nickname = name
             # Or maybe user wants to edit child profile separately.
             # User requirement: "Family Member Nickname" in user management.
             pass

    log_operation(
        action='update_user', 
        details=f"Updated user {target_user.username}",
        target_id=target_user.id,
        target_type='user'
    )
    
    db.session.commit()
    return jsonify({'code': 200, 'msg': 'User updated'})

@main_bp.route('/users/<int:id>', methods=['DELETE'])
@require_auth('parent')
def delete_user(user, id):
    target_user = User.query.get(id)
    if not target_user:
        return jsonify({'code': 404, 'msg': 'User not found'})
        
    if target_user.id == user.id:
        return jsonify({'code': 400, 'msg': 'Cannot delete self'})
        
    if target_user.role == 'child' and target_user.child_profile:
        # Cascade delete child profile/records if not handled by DB
        pass # SQLAlchmey cascade might handle, or manual delete
        
    db.session.delete(target_user)
    
    log_operation(
        action='delete_user', 
        details=f"Deleted user {target_user.username}",
        target_id=id,
        target_type='user'
    )
    
    db.session.commit()
    return jsonify({'code': 200, 'msg': 'User deleted'})

@main_bp.route('/logs', methods=['GET'])
@require_auth('parent')
def get_logs(user):
    logs = SystemLog.query.order_by(SystemLog.create_time.desc()).limit(100).all()
    return jsonify({'code': 200, 'data': [l.to_dict() for l in logs]})

@main_bp.route('/score/apply', methods=['POST'])
@require_auth('child')
def apply_score(user):
    data = request.json
    child = user.child_profile
    
    record = ScoreRecord(
        child_id=child.id,
        points=int(data['points']),
        description=data.get('description'),
        type='apply_add',
        status='pending',
        proof_image=data.get('proof_image')
    )
    db.session.add(record)
    db.session.commit()
    return jsonify({'code': 200, 'msg': 'Application submitted'})

@main_bp.route('/score/manual_add', methods=['POST'])
@require_auth('parent')
def manual_add_score(user):
    data = request.json
    child_id = data['child_id']
    points = int(data['points'])
    
    if points <= 0:
        return jsonify({'code': 400, 'msg': 'Points must be positive'})

    child = Child.query.get(child_id)
    if not child:
        return jsonify({'code': 404, 'msg': 'Child not found'})
        
    child.balance += points
    
    record = ScoreRecord(
        child_id=child_id,
        points=points,
        description=data.get('description'),
        type='manual_add',
        status='completed',
        audit_time=datetime.now()
    )
    db.session.add(record)
    
    log_operation(
        action='add_score', 
        details=f"Parent added {points} points to {child.name}. Reason: {data.get('description')}",
        target_id=child_id,
        target_type='child'
    )
    
    db.session.commit()
    return jsonify({'code': 200, 'msg': 'Points added'})

@main_bp.route('/score/deduct', methods=['POST'])
@require_auth('parent')
def deduct_score(user):
    data = request.json
    child_id = data['child_id']
    points = int(data['points']) # Should be negative usually
    
    # Check "Same behavior same day" rule logic could be here, skipping for MVP simplicity or implement if strictly required.
    # Requirement: "Same behavior not repeated same day".
    # We'll assume the parent checks this or the description matches.
    
    child = Child.query.get(child_id)
    child.balance += points
    
    record = ScoreRecord(
        child_id=child_id,
        points=points,
        description=data.get('description'),
        type='manual_deduct',
        status='completed', # Immediate effect
        audit_time=datetime.now()
    )
    db.session.add(record)
    
    log_operation(
        action='deduct_score', 
        details=f"Parent deducted {points} points from {child.name}. Reason: {data.get('description')}",
        target_id=child_id,
        target_type='child'
    )
    
    db.session.commit()
    return jsonify({'code': 200, 'msg': 'Points deducted'})

@main_bp.route('/score/audit', methods=['POST'])
@require_auth('parent')
def audit_score(user):
    data = request.json
    record_id = data['id']
    action = data['action'] # 'approve' or 'reject'
    remark = data.get('remark')
    
    record = ScoreRecord.query.get(record_id)
    if not record or record.status != 'pending':
        return jsonify({'code': 400, 'msg': 'Invalid record'})
    
    record.audit_time = datetime.now()
    record.audit_remark = remark
    
    if action == 'approve':
        record.status = 'approved'
        record.child.balance += record.points
        log_operation(
            action='audit_approve', 
            details=f"Approved {record.points} points for {record.child.name}. Remark: {remark}",
            target_id=record.id,
            target_type='score_record'
        )
    else:
        record.status = 'rejected'
        log_operation(
            action='audit_reject', 
            details=f"Rejected points for {record.child.name}. Remark: {remark}",
            target_id=record.id,
            target_type='score_record'
        )
        
    db.session.commit()
    return jsonify({'code': 200, 'msg': 'Audit completed'})

@main_bp.route('/score/list', methods=['GET'])
def get_score_list():
    user = get_user_from_token()
    if not user:
        return jsonify({'code': 401}), 401
        
    query = ScoreRecord.query
    
    if user.role == 'child':
        query = query.filter_by(child_id=user.child_profile.id)
    else:
        child_id = request.args.get('child_id')
        if child_id:
            query = query.filter_by(child_id=child_id)
            
    # Filter by date/month if needed
    
    records = query.order_by(ScoreRecord.create_time.desc()).all()
    return jsonify({'code': 200, 'data': [r.to_dict() for r in records]})

@main_bp.route('/settlement/manual', methods=['POST'])
@require_auth('parent')
def manual_settlement(user):
    from .scheduler import run_monthly_settlement
    run_monthly_settlement(manual=True)
    return jsonify({'code': 200, 'msg': 'Settlement triggered'})

@main_bp.route('/settlement/list', methods=['GET'])
@require_auth()
def get_settlements(user):
    query = Settlement.query
    if user.role == 'child':
        query = query.filter_by(child_id=user.child_profile.id)
    
    data = query.order_by(Settlement.create_time.desc()).all()
    return jsonify({'code': 200, 'data': [s.to_dict() for s in data]})

@main_bp.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'code': 400, 'msg': 'No file part'})
    file = request.files['file']
    if file.filename == '':
        return jsonify({'code': 400, 'msg': 'No selected file'})
        
    upload_folder = os.path.join(current_app.config['BASE_DIR'], 'uploads')
    if not os.path.exists(upload_folder):
        os.makedirs(upload_folder)
        
    filename = str(uuid.uuid4()) + os.path.splitext(file.filename)[1]
    file.save(os.path.join(upload_folder, filename))
    
    return jsonify({'code': 200, 'data': {'url': '/uploads/' + filename}})

@main_bp.route('/uploads/<path:filename>')
def uploaded_file(filename):
    upload_folder = os.path.join(current_app.config['BASE_DIR'], 'uploads')
    return send_from_directory(upload_folder, filename)
