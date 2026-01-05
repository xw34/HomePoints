from datetime import datetime
from . import db

class User(db.Model):
    __tablename__ = 'user'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(50), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # 'parent', 'child'
    nickname = db.Column(db.String(20)) # Optional nickname
    
    # Relationship to Child profile if role is child
    child_profile = db.relationship('Child', backref='user', uselist=False)

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'role': self.role,
            'nickname': self.nickname,
            'child_info': self.child_profile.to_dict() if self.child_profile else None
        }

class Child(db.Model):
    __tablename__ = 'child'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), unique=True, nullable=False)
    name = db.Column(db.String(50), nullable=False)
    balance = db.Column(db.Integer, default=0)
    
    # Extended Info
    gender = db.Column(db.String(10))
    age = db.Column(db.Integer)
    grade = db.Column(db.String(50))
    avatar = db.Column(db.String(200))
    tags = db.Column(db.String(500)) # JSON string or comma-separated
    hobbies = db.Column(db.String(500)) # JSON string or comma-separated

    records = db.relationship('ScoreRecord', backref='child', lazy=True)
    settlements = db.relationship('Settlement', backref='child', lazy=True)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'balance': self.balance,
            'gender': self.gender,
            'age': self.age,
            'grade': self.grade,
            'avatar': self.avatar,
            'tags': self.tags,
            'hobbies': self.hobbies
        }

class Rule(db.Model):
    __tablename__ = 'rule'
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.String(200), nullable=False)
    points = db.Column(db.Integer, nullable=False)  # Positive for reward, negative for punishment
    type = db.Column(db.String(20), nullable=False)  # 'reward', 'punishment'
    category = db.Column(db.String(50), default='其他') # '学习', '纪律', '生活'

    def to_dict(self):
        return {
            'id': self.id,
            'content': self.content,
            'points': self.points,
            'type': self.type,
            'category': self.category
        }

class ScoreRecord(db.Model):
    __tablename__ = 'score_record'
    id = db.Column(db.Integer, primary_key=True)
    child_id = db.Column(db.Integer, db.ForeignKey('child.id'), nullable=False)
    rule_id = db.Column(db.Integer, db.ForeignKey('rule.id'), nullable=True)
    points = db.Column(db.Integer, nullable=False)
    description = db.Column(db.String(200))
    # Types: 'manual_deduct' (Parent deduct), 'apply_add' (Child apply), 'system_deduct' (Auto)
    type = db.Column(db.String(20), nullable=False)
    # Status: 'pending', 'approved', 'rejected', 'completed' (for immediate actions)
    status = db.Column(db.String(20), default='completed') 
    proof_image = db.Column(db.String(200)) # Path to image
    create_time = db.Column(db.DateTime, default=datetime.now)
    audit_time = db.Column(db.DateTime)
    audit_remark = db.Column(db.String(200))

    def to_dict(self):
        return {
            'id': self.id,
            'child_name': self.child.name,
            'points': self.points,
            'description': self.description,
            'type': self.type,
            'status': self.status,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S'),
            'audit_time': self.audit_time.strftime('%Y-%m-%d %H:%M:%S') if self.audit_time else None,
            'audit_remark': self.audit_remark,
            'proof_image': self.proof_image
        }

class SystemLog(db.Model):
    __tablename__ = 'system_log'
    id = db.Column(db.Integer, primary_key=True)
    operator_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True) # Null for system
    action = db.Column(db.String(50), nullable=False) # 'audit', 'add_score', 'user_update'
    target_id = db.Column(db.Integer, nullable=True) # ID of object being operated on
    target_type = db.Column(db.String(20), nullable=True) # 'user', 'score_record', 'rule'
    details = db.Column(db.String(500))
    create_time = db.Column(db.DateTime, default=datetime.now)

    def to_dict(self):
        return {
            'id': self.id,
            'operator_id': self.operator_id,
            'action': self.action,
            'details': self.details,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S')
        }

class Settlement(db.Model):
    __tablename__ = 'settlement'
    id = db.Column(db.Integer, primary_key=True)
    child_id = db.Column(db.Integer, db.ForeignKey('child.id'), nullable=False)
    month = db.Column(db.String(7), nullable=False)  # YYYY-MM
    total_points = db.Column(db.Integer, nullable=False)
    cash_amount = db.Column(db.Float, nullable=False)
    create_time = db.Column(db.DateTime, default=datetime.now)

    def to_dict(self):
        return {
            'id': self.id,
            'child_name': self.child.name,
            'month': self.month,
            'total_points': self.total_points,
            'cash_amount': self.cash_amount,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S')
        }
