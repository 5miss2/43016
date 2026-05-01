from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from models import LotteryRule, User
from datetime import datetime

rules_bp = Blueprint('rules', __name__)

@rules_bp.route('', methods=['GET'])
def get_rules():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    is_active = request.args.get('is_active', None)
    
    query = LotteryRule.query
    
    if is_active is not None:
        is_active_bool = is_active.lower() == 'true'
        query = query.filter_by(is_active=is_active_bool)
    
    pagination = query.order_by(LotteryRule.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'rules': [rule.to_dict() for rule in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    }), 200

@rules_bp.route('/<int:rule_id>', methods=['GET'])
def get_rule(rule_id):
    rule = LotteryRule.query.get(rule_id)
    
    if not rule:
        return jsonify({'error': '规则不存在'}), 404
    
    return jsonify({'rule': rule.to_dict()}), 200

@rules_bp.route('/active', methods=['GET'])
def get_active_rules():
    now = datetime.utcnow()
    rules = LotteryRule.query.filter_by(is_active=True).filter(
        LotteryRule.start_time <= now,
        LotteryRule.end_time >= now
    ).order_by(LotteryRule.created_at.desc()).all()
    
    return jsonify({
        'rules': [rule.to_dict() for rule in rules]
    }), 200

@rules_bp.route('', methods=['POST'])
@jwt_required()
def create_rule():
    user_id = get_jwt_identity()
    current_user = User.query.get(user_id)
    
    if not current_user or not current_user.is_admin:
        return jsonify({'error': '权限不足'}), 403
    
    data = request.get_json()
    
    if not data or not data.get('name'):
        return jsonify({'error': '规则名称不能为空'}), 400
    
    start_time_str = data.get('start_time')
    end_time_str = data.get('end_time')
    
    if not start_time_str or not end_time_str:
        return jsonify({'error': '开始时间和结束时间不能为空'}), 400
    
    try:
        start_time = datetime.fromisoformat(start_time_str.replace('Z', '+00:00'))
        end_time = datetime.fromisoformat(end_time_str.replace('Z', '+00:00'))
    except ValueError:
        return jsonify({'error': '时间格式错误，请使用ISO格式'}), 400
    
    if start_time >= end_time:
        return jsonify({'error': '开始时间必须早于结束时间'}), 400
    
    rule = LotteryRule(
        name=data['name'],
        description=data.get('description'),
        start_time=start_time,
        end_time=end_time,
        daily_limit=data.get('daily_limit', 1),
        total_limit=data.get('total_limit'),
        is_active=data.get('is_active', True),
        winning_probability_adjustment=data.get('winning_probability_adjustment', 1.0)
    )
    
    db.session.add(rule)
    db.session.commit()
    
    return jsonify({
        'message': '规则创建成功',
        'rule': rule.to_dict()
    }), 201

@rules_bp.route('/<int:rule_id>', methods=['PUT'])
@jwt_required()
def update_rule(rule_id):
    user_id = get_jwt_identity()
    current_user = User.query.get(user_id)
    
    if not current_user or not current_user.is_admin:
        return jsonify({'error': '权限不足'}), 403
    
    rule = LotteryRule.query.get(rule_id)
    
    if not rule:
        return jsonify({'error': '规则不存在'}), 404
    
    data = request.get_json()
    
    if data.get('name'):
        rule.name = data['name']
    if data.get('description') is not None:
        rule.description = data['description']
    if data.get('start_time'):
        try:
            rule.start_time = datetime.fromisoformat(data['start_time'].replace('Z', '+00:00'))
        except ValueError:
            return jsonify({'error': '开始时间格式错误'}), 400
    if data.get('end_time'):
        try:
            rule.end_time = datetime.fromisoformat(data['end_time'].replace('Z', '+00:00'))
        except ValueError:
            return jsonify({'error': '结束时间格式错误'}), 400
    if rule.start_time >= rule.end_time:
        return jsonify({'error': '开始时间必须早于结束时间'}), 400
    if data.get('daily_limit') is not None:
        rule.daily_limit = data['daily_limit']
    if 'total_limit' in data:
        rule.total_limit = data['total_limit']
    if data.get('is_active') is not None:
        rule.is_active = data['is_active']
    if data.get('winning_probability_adjustment') is not None:
        rule.winning_probability_adjustment = data['winning_probability_adjustment']
    
    db.session.commit()
    
    return jsonify({
        'message': '规则更新成功',
        'rule': rule.to_dict()
    }), 200

@rules_bp.route('/<int:rule_id>', methods=['DELETE'])
@jwt_required()
def delete_rule(rule_id):
    user_id = get_jwt_identity()
    current_user = User.query.get(user_id)
    
    if not current_user or not current_user.is_admin:
        return jsonify({'error': '权限不足'}), 403
    
    rule = LotteryRule.query.get(rule_id)
    
    if not rule:
        return jsonify({'error': '规则不存在'}), 404
    
    if rule.participations:
        return jsonify({'error': '该规则已有用户参与记录，无法删除'}), 400
    
    db.session.delete(rule)
    db.session.commit()
    
    return jsonify({'message': '规则删除成功'}), 200
