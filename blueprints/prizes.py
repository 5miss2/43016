from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from models import Prize, User, WinningRecord
from sqlalchemy import and_

prizes_bp = Blueprint('prizes', __name__)

@prizes_bp.route('/types', methods=['GET'])
def get_prize_types():
    return jsonify({
        'types': [
            {'value': Prize.TYPE_PHYSICAL, 'label': '实物奖品'},
            {'value': Prize.TYPE_VIRTUAL, 'label': '虚拟奖品'},
            {'value': Prize.TYPE_COUPON, 'label': '优惠券'},
            {'value': Prize.TYPE_NONE, 'label': '无奖品（谢谢参与）'}
        ]
    }), 200

@prizes_bp.route('', methods=['GET'])
def get_prizes():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    
    page = max(1, page)
    per_page = max(1, min(100, per_page))
    
    is_active = request.args.get('is_active', None)
    has_stock = request.args.get('has_stock', None)
    prize_type = request.args.get('type', None)
    keyword = request.args.get('keyword', None)
    sort_by = request.args.get('sort_by', 'sort_order')
    sort_order = request.args.get('sort_order', 'asc')
    
    query = Prize.query.filter_by(is_deleted=False)
    
    if is_active is not None:
        is_active_bool = is_active.lower() == 'true'
        query = query.filter_by(is_active=is_active_bool)
    
    if has_stock is not None:
        has_stock_bool = has_stock.lower() == 'true'
        if has_stock_bool:
            query = query.filter(Prize.remaining_stock > 0)
        else:
            query = query.filter(Prize.remaining_stock == 0)
    
    if prize_type:
        query = query.filter_by(type=prize_type)
    
    if keyword:
        query = query.filter(
            Prize.name.contains(keyword) | 
            Prize.description.contains(keyword)
        )
    
    valid_sort_columns = ['sort_order', 'id', 'name', 'total_stock', 'remaining_stock', 'probability', 'created_at']
    if sort_by not in valid_sort_columns:
        sort_by = 'sort_order'
    
    sort_column = getattr(Prize, sort_by)
    if sort_order.lower() == 'desc':
        query = query.order_by(sort_column.desc(), Prize.id.asc())
    else:
        query = query.order_by(sort_column.asc(), Prize.id.asc())
    
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        'prizes': [prize.to_dict() for prize in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page,
        'per_page': per_page,
        'has_next': pagination.has_next,
        'has_prev': pagination.has_prev
    }), 200

@prizes_bp.route('/<int:prize_id>', methods=['GET'])
def get_prize(prize_id):
    prize = Prize.query.filter_by(id=prize_id, is_deleted=False).first()
    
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
    
    if not data:
        return jsonify({'error': '请求数据不能为空'}), 400
    
    errors = []
    
    name = data.get('name', '').strip()
    if not name:
        errors.append('奖品名称不能为空')
    elif len(name) > 100:
        errors.append('奖品名称不能超过100个字符')
    
    prize_type = data.get('type', Prize.TYPE_PHYSICAL)
    if not Prize.validate_type(prize_type):
        errors.append(f'无效的奖品类型，有效值为: {", ".join(Prize.VALID_TYPES)}')
    
    total_stock = data.get('total_stock', 0)
    if not isinstance(total_stock, int) or total_stock < 0:
        errors.append('总库存必须是非负整数')
    
    remaining_stock = data.get('remaining_stock', total_stock)
    if not isinstance(remaining_stock, int) or remaining_stock < 0:
        errors.append('剩余库存必须是非负整数')
    
    stock_valid, stock_error = Prize.validate_stock(total_stock, remaining_stock)
    if not stock_valid:
        errors.append(stock_error)
    
    probability = data.get('probability', 0.0)
    if not isinstance(probability, (int, float)):
        errors.append('中奖概率必须是数字')
    else:
        prob_valid, prob_error = Prize.validate_probability(float(probability))
        if not prob_valid:
            errors.append(prob_error)
    
    sort_order = data.get('sort_order', 0)
    if not isinstance(sort_order, int):
        errors.append('排序顺序必须是整数')
    
    description = data.get('description')
    if description is not None and len(description) > 5000:
        errors.append('奖品描述不能超过5000个字符')
    
    image_url = data.get('image_url')
    if image_url is not None and len(image_url) > 255:
        errors.append('图片URL不能超过255个字符')
    
    if errors:
        return jsonify({'errors': errors}), 400
    
    try:
        prize = Prize(
            name=name,
            description=description,
            type=prize_type,
            image_url=image_url,
            total_stock=total_stock,
            remaining_stock=remaining_stock,
            probability=float(probability),
            is_active=data.get('is_active', True),
            sort_order=sort_order
        )
        
        db.session.add(prize)
        db.session.commit()
        
        return jsonify({
            'message': '奖品创建成功',
            'prize': prize.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'创建奖品失败: {str(e)}'}), 500

@prizes_bp.route('/<int:prize_id>', methods=['PUT'])
@jwt_required()
def update_prize(prize_id):
    user_id = get_jwt_identity()
    current_user = User.query.get(user_id)
    
    if not current_user or not current_user.is_admin:
        return jsonify({'error': '权限不足'}), 403
    
    prize = Prize.query.filter_by(id=prize_id, is_deleted=False).first()
    
    if not prize:
        return jsonify({'error': '奖品不存在'}), 404
    
    data = request.get_json()
    
    if not data:
        return jsonify({'error': '请求数据不能为空'}), 400
    
    errors = []
    
    new_total_stock = prize.total_stock
    new_remaining_stock = prize.remaining_stock
    
    if 'name' in data:
        name = data['name'].strip() if data['name'] else ''
        if not name:
            errors.append('奖品名称不能为空')
        elif len(name) > 100:
            errors.append('奖品名称不能超过100个字符')
        else:
            prize.name = name
    
    if 'description' in data:
        description = data['description']
        if description is not None and len(description) > 5000:
            errors.append('奖品描述不能超过5000个字符')
        else:
            prize.description = description
    
    if 'type' in data:
        prize_type = data['type']
        if not Prize.validate_type(prize_type):
            errors.append(f'无效的奖品类型，有效值为: {", ".join(Prize.VALID_TYPES)}')
        else:
            prize.type = prize_type
    
    if 'image_url' in data:
        image_url = data['image_url']
        if image_url is not None and len(image_url) > 255:
            errors.append('图片URL不能超过255个字符')
        else:
            prize.image_url = image_url
    
    if 'total_stock' in data:
        total_stock = data['total_stock']
        if not isinstance(total_stock, int) or total_stock < 0:
            errors.append('总库存必须是非负整数')
        else:
            used_stock = prize.total_stock - prize.remaining_stock
            if total_stock < used_stock:
                errors.append(f'总库存不能小于已使用的库存数量 ({used_stock})')
            else:
                new_total_stock = total_stock
                new_remaining_stock = total_stock - used_stock
    
    if 'remaining_stock' in data:
        remaining_stock = data['remaining_stock']
        if not isinstance(remaining_stock, int) or remaining_stock < 0:
            errors.append('剩余库存必须是非负整数')
        else:
            new_remaining_stock = remaining_stock
    
    if 'total_stock' in data or 'remaining_stock' in data:
        stock_valid, stock_error = Prize.validate_stock(new_total_stock, new_remaining_stock)
        if not stock_valid:
            errors.append(stock_error)
        else:
            prize.total_stock = new_total_stock
            prize.remaining_stock = new_remaining_stock
    
    if 'probability' in data:
        probability = data['probability']
        if not isinstance(probability, (int, float)):
            errors.append('中奖概率必须是数字')
        else:
            prob_valid, prob_error = Prize.validate_probability(float(probability))
            if not prob_valid:
                errors.append(prob_error)
            else:
                prize.probability = float(probability)
    
    if 'is_active' in data:
        prize.is_active = data['is_active']
    
    if 'sort_order' in data:
        sort_order = data['sort_order']
        if not isinstance(sort_order, int):
            errors.append('排序顺序必须是整数')
        else:
            prize.sort_order = sort_order
    
    if errors:
        return jsonify({'errors': errors}), 400
    
    try:
        db.session.commit()
        
        return jsonify({
            'message': '奖品更新成功',
            'prize': prize.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'更新奖品失败: {str(e)}'}), 500

@prizes_bp.route('/<int:prize_id>', methods=['DELETE'])
@jwt_required()
def delete_prize(prize_id):
    user_id = get_jwt_identity()
    current_user = User.query.get(user_id)
    
    if not current_user or not current_user.is_admin:
        return jsonify({'error': '权限不足'}), 403
    
    prize = Prize.query.filter_by(id=prize_id, is_deleted=False).first()
    
    if not prize:
        return jsonify({'error': '奖品不存在'}), 404
    
    pending_winnings = WinningRecord.query.filter_by(
        prize_id=prize_id,
        status='pending'
    ).count()
    
    total_winnings = len(prize.winning_records)
    
    if pending_winnings > 0:
        return jsonify({
            'error': f'该奖品有 {pending_winnings} 个待核销的中奖记录，无法删除',
            'details': {
                'total_winnings': total_winnings,
                'pending_winnings': pending_winnings
            }
        }), 400
    
    try:
        prize.is_deleted = True
        prize.is_active = False
        db.session.commit()
        
        return jsonify({
            'message': '奖品删除成功（软删除）',
            'details': {
                'prize_id': prize_id,
                'prize_name': prize.name,
                'total_winnings_associated': total_winnings
            }
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'删除奖品失败: {str(e)}'}), 500

@prizes_bp.route('/<int:prize_id>/restore', methods=['POST'])
@jwt_required()
def restore_prize(prize_id):
    user_id = get_jwt_identity()
    current_user = User.query.get(user_id)
    
    if not current_user or not current_user.is_admin:
        return jsonify({'error': '权限不足'}), 403
    
    prize = Prize.query.filter_by(id=prize_id, is_deleted=True).first()
    
    if not prize:
        return jsonify({'error': '已删除的奖品不存在'}), 404
    
    try:
        prize.is_deleted = False
        db.session.commit()
        
        return jsonify({
            'message': '奖品恢复成功',
            'prize': prize.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'恢复奖品失败: {str(e)}'}), 500

@prizes_bp.route('/stock-alert', methods=['GET'])
@jwt_required()
def get_stock_alert():
    user_id = get_jwt_identity()
    current_user = User.query.get(user_id)
    
    if not current_user or not current_user.is_admin:
        return jsonify({'error': '权限不足'}), 403
    
    threshold = request.args.get('threshold', 5, type=int)
    threshold = max(0, threshold)
    
    low_stock_prizes = Prize.query.filter(
        and_(
            Prize.is_deleted == False,
            Prize.remaining_stock <= threshold,
            Prize.total_stock > 0
        )
    ).order_by(Prize.remaining_stock.asc()).all()
    
    out_of_stock_prizes = Prize.query.filter(
        and_(
            Prize.is_deleted == False,
            Prize.remaining_stock == 0,
            Prize.total_stock > 0
        )
    ).order_by(Prize.updated_at.desc()).all()
    
    return jsonify({
        'threshold': threshold,
        'low_stock': {
            'count': len(low_stock_prizes),
            'prizes': [prize.to_dict() for prize in low_stock_prizes]
        },
        'out_of_stock': {
            'count': len(out_of_stock_prizes),
            'prizes': [prize.to_dict() for prize in out_of_stock_prizes]
        }
    }), 200

@prizes_bp.route('/batch-update', methods=['POST'])
@jwt_required()
def batch_update_prizes():
    user_id = get_jwt_identity()
    current_user = User.query.get(user_id)
    
    if not current_user or not current_user.is_admin:
        return jsonify({'error': '权限不足'}), 403
    
    data = request.get_json()
    
    if not data or 'prize_ids' not in data:
        return jsonify({'error': '请求数据格式错误，需要提供prize_ids数组'}), 400
    
    prize_ids = data['prize_ids']
    updates = data.get('updates', {})
    
    if not isinstance(prize_ids, list) or len(prize_ids) == 0:
        return jsonify({'error': 'prize_ids必须是非空数组'}), 400
    
    if not isinstance(updates, dict) or len(updates) == 0:
        return jsonify({'error': 'updates必须是非空对象'}), 400
    
    valid_update_fields = ['is_active', 'sort_order', 'probability']
    invalid_fields = [key for key in updates.keys() if key not in valid_update_fields]
    
    if invalid_fields:
        return jsonify({
            'error': f'不支持的批量更新字段: {", ".join(invalid_fields)}',
            'valid_fields': valid_update_fields
        }), 400
    
    errors = []
    updated_prizes = []
    
    try:
        for prize_id in prize_ids:
            prize = Prize.query.filter_by(id=prize_id, is_deleted=False).first()
            
            if not prize:
                errors.append(f'奖品ID {prize_id} 不存在')
                continue
            
            if 'is_active' in updates:
                prize.is_active = updates['is_active']
            
            if 'sort_order' in updates:
                if not isinstance(updates['sort_order'], int):
                    errors.append(f'奖品ID {prize_id}: sort_order必须是整数')
                    continue
                prize.sort_order = updates['sort_order']
            
            if 'probability' in updates:
                probability = updates['probability']
                if not isinstance(probability, (int, float)):
                    errors.append(f'奖品ID {prize_id}: 中奖概率必须是数字')
                    continue
                prob_valid, prob_error = Prize.validate_probability(float(probability))
                if not prob_valid:
                    errors.append(f'奖品ID {prize_id}: {prob_error}')
                    continue
                prize.probability = float(probability)
            
            updated_prizes.append(prize.to_dict())
        
        if errors and len(errors) == len(prize_ids):
            return jsonify({'errors': errors}), 400
        
        db.session.commit()
        
        return jsonify({
            'message': f'批量更新完成，成功更新 {len(updated_prizes)} 个奖品',
            'updated_count': len(updated_prizes),
            'updated_prizes': updated_prizes,
            'errors': errors if errors else None
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'批量更新失败: {str(e)}'}), 500

@prizes_bp.route('/statistics', methods=['GET'])
@jwt_required()
def get_prize_statistics():
    user_id = get_jwt_identity()
    current_user = User.query.get(user_id)
    
    if not current_user or not current_user.is_admin:
        return jsonify({'error': '权限不足'}), 403
    
    total_prizes = Prize.query.filter_by(is_deleted=False).count()
    active_prizes = Prize.query.filter_by(is_deleted=False, is_active=True).count()
    inactive_prizes = total_prizes - active_prizes
    
    prizes_with_stock = Prize.query.filter(
        and_(
            Prize.is_deleted == False,
            Prize.remaining_stock > 0
        )
    ).count()
    
    prizes_out_of_stock = Prize.query.filter(
        and_(
            Prize.is_deleted == False,
            Prize.remaining_stock == 0,
            Prize.total_stock > 0
        )
    ).count()
    
    total_stock = db.session.query(db.func.sum(Prize.total_stock)).filter(
        Prize.is_deleted == False
    ).scalar() or 0
    
    total_remaining = db.session.query(db.func.sum(Prize.remaining_stock)).filter(
        Prize.is_deleted == False
    ).scalar() or 0
    
    total_used = total_stock - total_remaining
    
    type_stats = db.session.query(
        Prize.type,
        db.func.count(Prize.id).label('count'),
        db.func.sum(Prize.total_stock).label('total_stock'),
        db.func.sum(Prize.remaining_stock).label('remaining_stock')
    ).filter(Prize.is_deleted == False).group_by(Prize.type).all()
    
    type_statistics = []
    for stat in type_stats:
        type_statistics.append({
            'type': stat.type,
            'type_label': Prize(
                id=0, name='', type=stat.type, total_stock=0, remaining_stock=0
            ).get_type_label(),
            'count': stat.count,
            'total_stock': stat.total_stock or 0,
            'remaining_stock': stat.remaining_stock or 0,
            'used_stock': (stat.total_stock or 0) - (stat.remaining_stock or 0)
        })
    
    return jsonify({
        'overview': {
            'total_prizes': total_prizes,
            'active_prizes': active_prizes,
            'inactive_prizes': inactive_prizes,
            'prizes_with_stock': prizes_with_stock,
            'prizes_out_of_stock': prizes_out_of_stock
        },
        'stock_overview': {
            'total_stock': total_stock,
            'total_remaining': total_remaining,
            'total_used': total_used,
            'usage_rate': round((total_used / total_stock * 100), 2) if total_stock > 0 else 0
        },
        'type_statistics': type_statistics
    }), 200
