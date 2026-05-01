from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from models import User, Prize, LotteryRule, UserParticipation, WinningRecord, RedemptionRecord
from datetime import datetime, timedelta
from sqlalchemy import func, and_

statistics_bp = Blueprint('statistics', __name__)

@statistics_bp.route('/overview', methods=['GET'])
@jwt_required()
def get_overview():
    user_id = get_jwt_identity()
    current_user = User.query.get(user_id)
    
    if not current_user or not current_user.is_admin:
        return jsonify({'error': '权限不足'}), 403
    
    total_users = User.query.count()
    total_prizes = Prize.query.count()
    total_participations = UserParticipation.query.count()
    total_winnings = WinningRecord.query.count()
    total_redemptions = RedemptionRecord.query.count()
    
    active_rules = LotteryRule.query.filter_by(is_active=True).filter(
        LotteryRule.start_time <= datetime.utcnow(),
        LotteryRule.end_time >= datetime.utcnow()
    ).count()
    
    total_prize_stock = db.session.query(func.sum(Prize.total_stock)).scalar() or 0
    remaining_prize_stock = db.session.query(func.sum(Prize.remaining_stock)).scalar() or 0
    
    today = datetime.utcnow().date()
    start_of_day = datetime.combine(today, datetime.min.time())
    end_of_day = datetime.combine(today, datetime.max.time())
    
    today_participations = UserParticipation.query.filter(
        and_(
            UserParticipation.participation_time >= start_of_day,
            UserParticipation.participation_time <= end_of_day
        )
    ).count()
    
    today_winnings = WinningRecord.query.filter(
        and_(
            WinningRecord.winning_time >= start_of_day,
            WinningRecord.winning_time <= end_of_day
        )
    ).count()
    
    today_redemptions = RedemptionRecord.query.filter(
        and_(
            RedemptionRecord.redemption_time >= start_of_day,
            RedemptionRecord.redemption_time <= end_of_day
        )
    ).count()
    
    winning_rate = (total_winnings / total_participations * 100) if total_participations > 0 else 0
    redemption_rate = (total_redemptions / total_winnings * 100) if total_winnings > 0 else 0
    
    return jsonify({
        'total': {
            'users': total_users,
            'prizes': total_prizes,
            'participations': total_participations,
            'winnings': total_winnings,
            'redemptions': total_redemptions,
            'active_rules': active_rules
        },
        'stock': {
            'total': total_prize_stock,
            'remaining': remaining_prize_stock,
            'used': total_prize_stock - remaining_prize_stock
        },
        'today': {
            'participations': today_participations,
            'winnings': today_winnings,
            'redemptions': today_redemptions
        },
        'rates': {
            'winning_rate': round(winning_rate, 2),
            'redemption_rate': round(redemption_rate, 2)
        }
    }), 200

@statistics_bp.route('/prizes', methods=['GET'])
@jwt_required()
def get_prize_statistics():
    user_id = get_jwt_identity()
    current_user = User.query.get(user_id)
    
    if not current_user or not current_user.is_admin:
        return jsonify({'error': '权限不足'}), 403
    
    prizes = Prize.query.all()
    
    prize_stats = []
    for prize in prizes:
        winning_count = WinningRecord.query.filter_by(prize_id=prize.id).count()
        redemption_count = db.session.query(RedemptionRecord).join(
            WinningRecord, RedemptionRecord.winning_record_id == WinningRecord.id
        ).filter(WinningRecord.prize_id == prize.id).count()
        
        prize_stats.append({
            'prize': prize.to_dict(),
            'winning_count': winning_count,
            'redemption_count': redemption_count,
            'remaining_stock': prize.remaining_stock,
            'used_stock': prize.total_stock - prize.remaining_stock
        })
    
    return jsonify({'prize_statistics': prize_stats}), 200

@statistics_bp.route('/participation-trend', methods=['GET'])
@jwt_required()
def get_participation_trend():
    user_id = get_jwt_identity()
    current_user = User.query.get(user_id)
    
    if not current_user or not current_user.is_admin:
        return jsonify({'error': '权限不足'}), 403
    
    days = request.args.get('days', 7, type=int)
    if days < 1:
        days = 7
    if days > 30:
        days = 30
    
    trend_data = []
    today = datetime.utcnow().date()
    
    for i in range(days - 1, -1, -1):
        date = today - timedelta(days=i)
        start_of_day = datetime.combine(date, datetime.min.time())
        end_of_day = datetime.combine(date, datetime.max.time())
        
        participation_count = UserParticipation.query.filter(
            and_(
                UserParticipation.participation_time >= start_of_day,
                UserParticipation.participation_time <= end_of_day
            )
        ).count()
        
        winning_count = WinningRecord.query.filter(
            and_(
                WinningRecord.winning_time >= start_of_day,
                WinningRecord.winning_time <= end_of_day
            )
        ).count()
        
        redemption_count = RedemptionRecord.query.filter(
            and_(
                RedemptionRecord.redemption_time >= start_of_day,
                RedemptionRecord.redemption_time <= end_of_day
            )
        ).count()
        
        trend_data.append({
            'date': date.isoformat(),
            'participations': participation_count,
            'winnings': winning_count,
            'redemptions': redemption_count
        })
    
    return jsonify({
        'trend_data': trend_data,
        'days': days
    }), 200

@statistics_bp.route('/user-stats', methods=['GET'])
@jwt_required()
def get_user_statistics():
    user_id = get_jwt_identity()
    current_user = User.query.get(user_id)
    
    if not current_user or not current_user.is_admin:
        return jsonify({'error': '权限不足'}), 403
    
    total_users = User.query.count()
    
    users_with_participations = db.session.query(User).join(
        UserParticipation, User.id == UserParticipation.user_id
    ).distinct().count()
    
    users_with_winnings = db.session.query(User).join(
        WinningRecord, User.id == WinningRecord.user_id
    ).distinct().count()
    
    users_with_redemptions = db.session.query(User).join(
        RedemptionRecord, User.id == RedemptionRecord.user_id
    ).distinct().count()
    
    total_participations = UserParticipation.query.count()
    avg_participations_per_user = total_participations / total_users if total_users > 0 else 0
    
    return jsonify({
        'user_statistics': {
            'total_users': total_users,
            'users_with_participations': users_with_participations,
            'users_with_winnings': users_with_winnings,
            'users_with_redemptions': users_with_redemptions,
            'participation_rate': round(users_with_participations / total_users * 100, 2) if total_users > 0 else 0,
            'avg_participations_per_user': round(avg_participations_per_user, 2)
        }
    }), 200

@statistics_bp.route('/my-stats', methods=['GET'])
@jwt_required()
def get_my_statistics():
    user_id = get_jwt_identity()
    
    total_participations = UserParticipation.query.filter_by(user_id=user_id).count()
    total_winnings = WinningRecord.query.filter_by(user_id=user_id).count()
    total_redemptions = RedemptionRecord.query.filter_by(user_id=user_id).count()
    
    pending_winnings = WinningRecord.query.filter_by(
        user_id=user_id,
        status='pending'
    ).count()
    
    redeemed_winnings = WinningRecord.query.filter_by(
        user_id=user_id,
        status='redeemed'
    ).count()
    
    prizes_won = db.session.query(Prize, func.count(WinningRecord.id).label('count')).join(
        WinningRecord, Prize.id == WinningRecord.prize_id
    ).filter(WinningRecord.user_id == user_id).group_by(Prize.id).all()
    
    prize_list = []
    for prize, count in prizes_won:
        prize_dict = prize.to_dict()
        prize_dict['winning_count'] = count
        prize_list.append(prize_dict)
    
    winning_rate = (total_winnings / total_participations * 100) if total_participations > 0 else 0
    redemption_rate = (total_redemptions / total_winnings * 100) if total_winnings > 0 else 0
    
    return jsonify({
        'my_statistics': {
            'total_participations': total_participations,
            'total_winnings': total_winnings,
            'total_redemptions': total_redemptions,
            'pending_winnings': pending_winnings,
            'redeemed_winnings': redeemed_winnings,
            'winning_rate': round(winning_rate, 2),
            'redemption_rate': round(redemption_rate, 2),
            'prizes_won': prize_list
        }
    }), 200
