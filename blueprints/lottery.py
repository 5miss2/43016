import random
import uuid
from datetime import datetime, timedelta
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from models import User, Prize, LotteryRule, UserParticipation, WinningRecord
from sqlalchemy import func, and_

lottery_bp = Blueprint('lottery', __name__)

def generate_winning_code():
    return str(uuid.uuid4()).replace('-', '').upper()[:12]

def get_user_daily_participations(user_id, rule_id):
    today = datetime.utcnow().date()
    start_of_day = datetime.combine(today, datetime.min.time())
    end_of_day = datetime.combine(today, datetime.max.time())
    
    return UserParticipation.query.filter(
        and_(
            UserParticipation.user_id == user_id,
            UserParticipation.rule_id == rule_id,
            UserParticipation.participation_time >= start_of_day,
            UserParticipation.participation_time <= end_of_day
        )
    ).count()

def get_user_total_participations(user_id, rule_id):
    return UserParticipation.query.filter_by(
        user_id=user_id,
        rule_id=rule_id
    ).count()

def select_prize(rule):
    active_prizes = Prize.query.filter_by(is_active=True).filter(Prize.remaining_stock > 0).all()
    
    if not active_prizes:
        return None
    
    total_probability = sum(prize.probability for prize in active_prizes)
    
    adjustment = rule.winning_probability_adjustment if rule else 1.0
    
    random_value = random.random()
    cumulative_probability = 0.0
    
    for prize in active_prizes:
        adjusted_probability = (prize.probability / total_probability) * adjustment if total_probability > 0 else 0
        cumulative_probability += adjusted_probability
        
        if random_value <= cumulative_probability:
            return prize
    
    return None

@lottery_bp.route('/draw', methods=['POST'])
@jwt_required()
def draw():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': '用户不存在'}), 404
    
    data = request.get_json()
    rule_id = data.get('rule_id') if data else None
    
    if not rule_id:
        now = datetime.utcnow()
        rule = LotteryRule.query.filter_by(is_active=True).filter(
            LotteryRule.start_time <= now,
            LotteryRule.end_time >= now
        ).first()
    else:
        rule = LotteryRule.query.get(rule_id)
    
    if not rule:
        return jsonify({'error': '没有可用的抽奖规则'}), 404
    
    if not rule.is_active:
        return jsonify({'error': '该抽奖规则已停用'}), 400
    
    if not rule.is_valid_time():
        return jsonify({'error': '不在活动时间范围内'}), 400
    
    daily_count = get_user_daily_participations(user_id, rule.id)
    if daily_count >= rule.daily_limit:
        return jsonify({'error': f'今日已达到参与次数上限 ({rule.daily_limit}次)'}), 400
    
    if rule.total_limit:
        total_count = get_user_total_participations(user_id, rule.id)
        if total_count >= rule.total_limit:
            return jsonify({'error': f'已达到总参与次数上限 ({rule.total_limit}次)'}), 400
    
    participation = UserParticipation(
        user_id=user_id,
        rule_id=rule.id,
        ip_address=request.remote_addr,
        user_agent=request.user_agent.string if request.user_agent else None
    )
    db.session.add(participation)
    db.session.flush()
    
    selected_prize = select_prize(rule)
    
    if selected_prize:
        if selected_prize.remaining_stock <= 0:
            winning_record = None
        else:
            selected_prize.remaining_stock -= 1
            
            winning_code = generate_winning_code()
            expire_time = datetime.utcnow() + timedelta(days=30)
            
            winning_record = WinningRecord(
                user_id=user_id,
                prize_id=selected_prize.id,
                participation_id=participation.id,
                winning_time=datetime.utcnow(),
                status='pending',
                winning_code=winning_code,
                expire_time=expire_time
            )
            db.session.add(winning_record)
    else:
        winning_record = None
    
    db.session.commit()
    
    result = {
        'participation_id': participation.id,
        'participation_time': participation.participation_time.isoformat(),
        'is_winner': winning_record is not None
    }
    
    if winning_record:
        result['winning_record'] = winning_record.to_dict()
        result['prize'] = selected_prize.to_dict()
    else:
        result['message'] = '很遗憾，这次没有中奖，请再试一次！'
    
    return jsonify(result), 200

@lottery_bp.route('/check-limit', methods=['GET'])
@jwt_required()
def check_limit():
    user_id = get_jwt_identity()
    rule_id = request.args.get('rule_id', type=int)
    
    if not rule_id:
        now = datetime.utcnow()
        rule = LotteryRule.query.filter_by(is_active=True).filter(
            LotteryRule.start_time <= now,
            LotteryRule.end_time >= now
        ).first()
    else:
        rule = LotteryRule.query.get(rule_id)
    
    if not rule:
        return jsonify({'error': '没有可用的抽奖规则'}), 404
    
    daily_count = get_user_daily_participations(user_id, rule.id)
    total_count = get_user_total_participations(user_id, rule.id)
    
    return jsonify({
        'rule_id': rule.id,
        'rule_name': rule.name,
        'daily_limit': rule.daily_limit,
        'daily_used': daily_count,
        'daily_remaining': max(0, rule.daily_limit - daily_count),
        'total_limit': rule.total_limit,
        'total_used': total_count,
        'total_remaining': max(0, rule.total_limit - total_count) if rule.total_limit else None,
        'can_participate': daily_count < rule.daily_limit and (not rule.total_limit or total_count < rule.total_limit)
    }), 200

@lottery_bp.route('/my-participations', methods=['GET'])
@jwt_required()
def my_participations():
    user_id = get_jwt_identity()
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    
    pagination = UserParticipation.query.filter_by(user_id=user_id).order_by(
        UserParticipation.participation_time.desc()
    ).paginate(page=page, per_page=per_page, error_out=False)
    
    participations = []
    for p in pagination.items:
        p_dict = p.to_dict()
        if p.winning_record:
            p_dict['winning_record'] = p.winning_record.to_dict()
            p_dict['prize'] = p.winning_record.prize.to_dict() if p.winning_record.prize else None
        participations.append(p_dict)
    
    return jsonify({
        'participations': participations,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    }), 200
