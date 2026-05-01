from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from models import User, WinningRecord, RedemptionRecord
from datetime import datetime

records_bp = Blueprint('records', __name__)

@records_bp.route('/winning', methods=['GET'])
@jwt_required()
def get_winning_records():
    user_id = get_jwt_identity()
    current_user = User.query.get(user_id)
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    status = request.args.get('status', None)
    
    query = WinningRecord.query
    
    if not current_user or not current_user.is_admin:
        query = query.filter_by(user_id=user_id)
    
    if status:
        query = query.filter_by(status=status)
    
    pagination = query.order_by(WinningRecord.winning_time.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    records = []
    for record in pagination.items:
        record_dict = record.to_dict()
        if record.prize:
            record_dict['prize'] = record.prize.to_dict()
        records.append(record_dict)
    
    return jsonify({
        'records': records,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    }), 200

@records_bp.route('/winning/<int:record_id>', methods=['GET'])
@jwt_required()
def get_winning_record(record_id):
    user_id = get_jwt_identity()
    current_user = User.query.get(user_id)
    
    record = WinningRecord.query.get(record_id)
    
    if not record:
        return jsonify({'error': '中奖记录不存在'}), 404
    
    if not current_user.is_admin and record.user_id != user_id:
        return jsonify({'error': '权限不足'}), 403
    
    record_dict = record.to_dict()
    if record.prize:
        record_dict['prize'] = record.prize.to_dict()
    if record.redemption_record:
        record_dict['redemption_record'] = record.redemption_record.to_dict()
    
    return jsonify({'record': record_dict}), 200

@records_bp.route('/winning/<int:record_id>/cancel', methods=['POST'])
@jwt_required()
def cancel_winning_record(record_id):
    user_id = get_jwt_identity()
    current_user = User.query.get(user_id)
    
    if not current_user or not current_user.is_admin:
        return jsonify({'error': '权限不足'}), 403
    
    record = WinningRecord.query.get(record_id)
    
    if not record:
        return jsonify({'error': '中奖记录不存在'}), 404
    
    if record.status == 'redeemed':
        return jsonify({'error': '已核销的中奖记录无法取消'}), 400
    
    if record.prize:
        record.prize.remaining_stock += 1
    
    record.status = 'cancelled'
    db.session.commit()
    
    return jsonify({
        'message': '中奖记录已取消',
        'record': record.to_dict()
    }), 200

@records_bp.route('/redemption', methods=['GET'])
@jwt_required()
def get_redemption_records():
    user_id = get_jwt_identity()
    current_user = User.query.get(user_id)
    
    if not current_user or not current_user.is_admin:
        return jsonify({'error': '权限不足'}), 403
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    
    pagination = RedemptionRecord.query.order_by(
        RedemptionRecord.redemption_time.desc()
    ).paginate(page=page, per_page=per_page, error_out=False)
    
    records = []
    for record in pagination.items:
        record_dict = record.to_dict()
        if record.winning_record:
            record_dict['winning_record'] = record.winning_record.to_dict()
            if record.winning_record.prize:
                record_dict['prize'] = record.winning_record.prize.to_dict()
        records.append(record_dict)
    
    return jsonify({
        'records': records,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    }), 200

@records_bp.route('/redeem', methods=['POST'])
@jwt_required()
def redeem_prize():
    user_id = get_jwt_identity()
    current_user = User.query.get(user_id)
    
    data = request.get_json()
    winning_code = data.get('winning_code') if data else None
    
    if not winning_code:
        return jsonify({'error': '核销码不能为空'}), 400
    
    winning_record = WinningRecord.query.filter_by(winning_code=winning_code).first()
    
    if not winning_record:
        return jsonify({'error': '无效的核销码'}), 404
    
    if not current_user.is_admin and winning_record.user_id != user_id:
        return jsonify({'error': '权限不足'}), 403
    
    if winning_record.status == 'redeemed':
        return jsonify({'error': '该奖品已被核销'}), 400
    
    if winning_record.status == 'expired':
        return jsonify({'error': '该奖品已过期'}), 400
    
    if winning_record.status == 'cancelled':
        return jsonify({'error': '该中奖记录已被取消'}), 400
    
    now = datetime.utcnow()
    if winning_record.expire_time and now > winning_record.expire_time:
        winning_record.status = 'expired'
        db.session.commit()
        return jsonify({'error': '该奖品已过期'}), 400
    
    redemption_record = RedemptionRecord(
        winning_record_id=winning_record.id,
        user_id=winning_record.user_id,
        redemption_time=now,
        redemption_code=winning_code,
        operator_id=user_id if current_user.is_admin else None,
        remarks=data.get('remarks') if data else None
    )
    
    winning_record.status = 'redeemed'
    
    db.session.add(redemption_record)
    db.session.commit()
    
    return jsonify({
        'message': '核销成功',
        'redemption_record': redemption_record.to_dict(),
        'winning_record': winning_record.to_dict()
    }), 200

@records_bp.route('/my-winnings', methods=['GET'])
@jwt_required()
def get_my_winnings():
    user_id = get_jwt_identity()
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    status = request.args.get('status', None)
    
    query = WinningRecord.query.filter_by(user_id=user_id)
    
    if status:
        query = query.filter_by(status=status)
    
    pagination = query.order_by(WinningRecord.winning_time.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    records = []
    for record in pagination.items:
        record_dict = record.to_dict()
        if record.prize:
            record_dict['prize'] = record.prize.to_dict()
        if record.redemption_record:
            record_dict['redemption_record'] = record.redemption_record.to_dict()
        records.append(record_dict)
    
    return jsonify({
        'records': records,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    }), 200
