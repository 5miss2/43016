from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from app import db

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=True)
    phone = db.Column(db.String(20), unique=True, nullable=True)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    participations = db.relationship('UserParticipation', backref='user', lazy=True)
    winning_records = db.relationship('WinningRecord', backref='user', lazy=True)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'phone': self.phone,
            'is_admin': self.is_admin,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class Prize(db.Model):
    __tablename__ = 'prizes'
    
    TYPE_PHYSICAL = 'physical'
    TYPE_VIRTUAL = 'virtual'
    TYPE_COUPON = 'coupon'
    TYPE_NONE = 'none'
    
    VALID_TYPES = [TYPE_PHYSICAL, TYPE_VIRTUAL, TYPE_COUPON, TYPE_NONE]
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    type = db.Column(db.String(50), nullable=False, default=TYPE_PHYSICAL)
    image_url = db.Column(db.String(255), nullable=True)
    total_stock = db.Column(db.Integer, default=0)
    remaining_stock = db.Column(db.Integer, default=0)
    probability = db.Column(db.Float, default=0.0)
    is_active = db.Column(db.Boolean, default=True)
    is_deleted = db.Column(db.Boolean, default=False)
    sort_order = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    winning_records = db.relationship('WinningRecord', backref='prize', lazy=True)
    
    @staticmethod
    def validate_type(prize_type):
        return prize_type in Prize.VALID_TYPES
    
    @staticmethod
    def validate_stock(total_stock, remaining_stock):
        if total_stock < 0 or remaining_stock < 0:
            return False, '库存值不能为负数'
        if remaining_stock > total_stock:
            return False, '剩余库存不能大于总库存'
        return True, None
    
    @staticmethod
    def validate_probability(probability):
        if probability < 0 or probability > 1:
            return False, '中奖概率必须在0到1之间'
        return True, None
    
    def has_stock(self):
        return self.remaining_stock > 0
    
    def get_stock_usage_rate(self):
        if self.total_stock == 0:
            return 0.0
        return (self.total_stock - self.remaining_stock) / self.total_stock
    
    def get_type_label(self):
        type_labels = {
            Prize.TYPE_PHYSICAL: '实物奖品',
            Prize.TYPE_VIRTUAL: '虚拟奖品',
            Prize.TYPE_COUPON: '优惠券',
            Prize.TYPE_NONE: '无奖品（谢谢参与）'
        }
        return type_labels.get(self.type, '未知类型')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'type': self.type,
            'type_label': self.get_type_label(),
            'image_url': self.image_url,
            'total_stock': self.total_stock,
            'remaining_stock': self.remaining_stock,
            'used_stock': self.total_stock - self.remaining_stock,
            'stock_usage_rate': round(self.get_stock_usage_rate() * 100, 2),
            'probability': self.probability,
            'probability_percent': round(self.probability * 100, 2),
            'is_active': self.is_active,
            'is_deleted': self.is_deleted,
            'has_stock': self.has_stock(),
            'sort_order': self.sort_order,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class LotteryRule(db.Model):
    __tablename__ = 'lottery_rules'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    start_time = db.Column(db.DateTime, nullable=False)
    end_time = db.Column(db.DateTime, nullable=False)
    daily_limit = db.Column(db.Integer, default=1)  # 每日参与次数限制
    total_limit = db.Column(db.Integer, nullable=True)  # 总参与次数限制
    is_active = db.Column(db.Boolean, default=True)
    winning_probability_adjustment = db.Column(db.Float, default=1.0)  # 中奖概率调整系数
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    participations = db.relationship('UserParticipation', backref='rule', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'start_time': self.start_time.isoformat() if self.start_time else None,
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'daily_limit': self.daily_limit,
            'total_limit': self.total_limit,
            'is_active': self.is_active,
            'winning_probability_adjustment': self.winning_probability_adjustment,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def is_valid_time(self):
        now = datetime.utcnow()
        return self.start_time <= now <= self.end_time

class UserParticipation(db.Model):
    __tablename__ = 'user_participations'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    rule_id = db.Column(db.Integer, db.ForeignKey('lottery_rules.id'), nullable=False)
    participation_time = db.Column(db.DateTime, default=datetime.utcnow)
    ip_address = db.Column(db.String(50), nullable=True)
    user_agent = db.Column(db.String(255), nullable=True)
    
    winning_record = db.relationship('WinningRecord', backref='participation', uselist=False, lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'rule_id': self.rule_id,
            'participation_time': self.participation_time.isoformat() if self.participation_time else None,
            'ip_address': self.ip_address
        }

class WinningRecord(db.Model):
    __tablename__ = 'winning_records'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    prize_id = db.Column(db.Integer, db.ForeignKey('prizes.id'), nullable=False)
    participation_id = db.Column(db.Integer, db.ForeignKey('user_participations.id'), nullable=False)
    winning_time = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(50), default='pending')  # pending, redeemed, expired
    winning_code = db.Column(db.String(100), unique=True, nullable=True)
    expire_time = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    redemption_record = db.relationship('RedemptionRecord', backref='winning_record', uselist=False, lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'prize_id': self.prize_id,
            'participation_id': self.participation_id,
            'winning_time': self.winning_time.isoformat() if self.winning_time else None,
            'status': self.status,
            'winning_code': self.winning_code,
            'expire_time': self.expire_time.isoformat() if self.expire_time else None,
            'prize_name': self.prize.name if self.prize else None,
            'prize_type': self.prize.type if self.prize else None
        }

class RedemptionRecord(db.Model):
    __tablename__ = 'redemption_records'
    
    id = db.Column(db.Integer, primary_key=True)
    winning_record_id = db.Column(db.Integer, db.ForeignKey('winning_records.id'), nullable=False)
    user_id = db.Column(db.Integer, nullable=False)
    redemption_time = db.Column(db.DateTime, default=datetime.utcnow)
    redemption_code = db.Column(db.String(100), nullable=True)
    operator_id = db.Column(db.Integer, nullable=True)  # 核销操作人ID（如果是管理员核销）
    remarks = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'winning_record_id': self.winning_record_id,
            'user_id': self.user_id,
            'redemption_time': self.redemption_time.isoformat() if self.redemption_time else None,
            'redemption_code': self.redemption_code,
            'operator_id': self.operator_id,
            'remarks': self.remarks
        }
