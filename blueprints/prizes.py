from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from models import Prize, User

prizes_bp = Blueprint('prizes', __name__)

@prizes_bp.route('', methods=['GET'])
def get_prizes():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    is_active = request.args.get('is_active', None)
    
    query = Prize.query
    
    if is_active is not None:
        is_active_bool = is_active.lower() == 'true'
        query = query.filter_by(is_active=is_active_bool)
    
    pagination = query.order_by(Prize.sort_order.asc(), Prize.id.asc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'prizes': [prize.to_dict() for prize in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    }), 200

@prizes_bp.route('/<int:prize_id>', methods=['GET'])
def get_prize(prize_id):
    prize = Prize.query.get(prize_id)
    
    if not prize:
        return jsonify({'error': '奖品不存在'}), 404
    
    return jsonify({'prize': prize.to_dict()}), 200

@prizes_bp.route('', methods=['POST'])
@jwt_required()
def create_prize():
    user_id = get_jwt_identity()
    current_user = User.query.get(user_id)
    
    if not current_user or not current_user.is_admin:
        return jsonify({'error': '权限不足'}), 403
    
    data = request.get_json()
    
    if not data or not data.get('name'):
        return jsonify({'error': '奖品名称不能为空'}), 400
    
    if data.get('probability') is not None and (data['probability'] < 0 or data['probability'] > 1):
        return jsonify({'error': '中奖概率必须在0到1之间'}), 400
    
    prize = Prize(
        name=data['name'],
        description=data.get('description'),
        type=data.get('type', 'physical'),
        image_url=data.get('image_url'),
        total_stock=data.get('total_stock', 0),
        remaining_stock=data.get('remaining_stock', data.get('total_stock', 0)),
        probability=data.get('probability', 0.0),
        is_active=data.get('is_active', True),
        sort_order=data.get('sort_order', 0)
    )
    
    db.session.add(prize)
    db.session.commit()
    
    return jsonify({
        'message': '奖品创建成功',
        'prize': prize.to_dict()
    }), 201

@prizes_bp.route('/<int:prize_id>', methods=['PUT'])
@jwt_required()
def update_prize(prize_id):
    user_id = get_jwt_identity()
    current_user = User.query.get(user_id)
    
    if not current_user or not current_user.is_admin:
        return jsonify({'error': '权限不足'}), 403
    
    prize = Prize.query.get(prize_id)
    
    if not prize:
        return jsonify({'error': '奖品不存在'}), 404
    
    data = request.get_json()
    
    if data.get('name'):
        prize.name = data['name']
    if data.get('description') is not None:
        prize.description = data['description']
    if data.get('type'):
        prize.type = data['type']
    if data.get('image_url') is not None:
        prize.image_url = data['image_url']
    if data.get('total_stock') is not None:
        prize.total_stock = data['total_stock']
    if data.get('remaining_stock') is not None:
        if data['remaining_stock'] > prize.total_stock:
            return jsonify({'error': '剩余库存不能大于总库存'}), 400
        prize.remaining_stock = data['remaining_stock']
    if data.get('probability') is not None:
        if data['probability'] < 0 or data['probability'] > 1:
            return jsonify({'error': '中奖概率必须在0到1之间'}), 400
        prize.probability = data['probability']
    if data.get('is_active') is not None:
        prize.is_active = data['is_active']
    if data.get('sort_order') is not None:
        prize.sort_order = data['sort_order']
    
    db.session.commit()
    
    return jsonify({
        'message': '奖品更新成功',
        'prize': prize.to_dict()
    }), 200

@prizes_bp.route('/<int:prize_id>', methods=['DELETE'])
@jwt_required()
def delete_prize(prize_id):
    user_id = get_jwt_identity()
    current_user = User.query.get(user_id)
    
    if not current_user or not current_user.is_admin:
        return jsonify({'error': '权限不足'}), 403
    
    prize = Prize.query.get(prize_id)
    
    if not prize:
        return jsonify({'error': '奖品不存在'}), 404
    
    if prize.winning_records:
        return jsonify({'error': '该奖品已有中奖记录，无法删除'}), 400
    
    db.session.delete(prize)
    db.session.commit()
    
    return jsonify({'message': '奖品删除成功'}), 200
