"""
Notification routes for TownCart.
Handles notification sending and retrieval.
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models.notification import NotificationModel
from app.models.shop import ShopModel
from app.models.product import ProductModel
from app.models.user import UserModel
from app import socketio

notifications_bp = Blueprint('notifications', __name__)


@notifications_bp.route('', methods=['POST'])
@jwt_required()
def send_notification():
    """
    Send a notification to shop followers (shopkeeper only).
    
    Expected JSON body:
    {
        "type": "new_product" | "discount" | "bargain_offer" | "general",
        "message": "Check out our new products!",
        "product_id": "..." (optional)
    }
    """
    user_id = get_jwt_identity()
    user = UserModel.find_by_id(user_id)
    
    if user['role'] != 'shopkeeper':
        return jsonify({'error': 'Only shopkeepers can send notifications'}), 403
    
    shop = ShopModel.find_by_owner(user_id)
    if not shop:
        return jsonify({'error': 'You have not created a shop yet'}), 404
    
    data = request.get_json()
    
    # Validate input
    if not data.get('type') or not data.get('message'):
        return jsonify({'error': 'type and message are required'}), 400
    
    valid_types = [
        NotificationModel.TYPE_NEW_PRODUCT,
        NotificationModel.TYPE_DISCOUNT,
        NotificationModel.TYPE_BARGAIN_OFFER,
        NotificationModel.TYPE_GENERAL
    ]
    
    if data['type'] not in valid_types:
        return jsonify({
            'error': f'Invalid type. Valid options: {", ".join(valid_types)}'
        }), 400
    
    # Get shop followers
    followers = shop.get('followers', [])
    
    if not followers:
        return jsonify({
            'message': 'No followers to notify',
            'recipients_count': 0
        }), 200
    
    # Validate product_id if provided
    product_id = data.get('product_id')
    if product_id:
        product = ProductModel.find_by_id(product_id)
        if not product or str(product['shop_id']) != str(shop['_id']):
            return jsonify({'error': 'Invalid product_id'}), 400
    
    # Create notification
    notification = NotificationModel.create_notification(
        shop_id=str(shop['_id']),
        notification_type=data['type'],
        message=data['message'],
        recipients=followers,
        product_id=product_id
    )
    
    # Emit real-time notification via Socket.IO
    for follower_id in followers:
        socketio.emit('new_notification', {
            'notification': NotificationModel.to_json(notification),
            'shop_name': shop['shop_name']
        }, room=str(follower_id))
    
    return jsonify({
        'message': 'Notification sent successfully',
        'notification': NotificationModel.to_json(notification),
        'recipients_count': len(followers)
    }), 201


@notifications_bp.route('', methods=['GET'])
@jwt_required()
def get_notifications():
    """
    Get notifications for the current user.
    """
    user_id = get_jwt_identity()
    
    limit = request.args.get('limit', 50, type=int)
    notifications = NotificationModel.find_for_user(user_id, limit=limit)
    
    # Enrich with shop info
    enriched_notifications = []
    for notification in notifications:
        shop = ShopModel.find_by_id(notification['shop_id'])
        product = None
        if notification.get('product_id'):
            product = ProductModel.find_by_id(notification['product_id'])
        
        enriched_notifications.append({
            'notification': NotificationModel.to_json(notification, user_id),
            'shop': ShopModel.to_json(shop) if shop else None,
            'product': ProductModel.to_json(product) if product else None
        })
    
    return jsonify({
        'notifications': enriched_notifications,
        'count': len(enriched_notifications)
    }), 200


@notifications_bp.route('/unread', methods=['GET'])
@jwt_required()
def get_unread_notifications():
    """
    Get unread notifications for the current user.
    """
    user_id = get_jwt_identity()
    
    notifications = NotificationModel.find_unread_for_user(user_id)
    
    # Enrich with shop info
    enriched_notifications = []
    for notification in notifications:
        shop = ShopModel.find_by_id(notification['shop_id'])
        product = None
        if notification.get('product_id'):
            product = ProductModel.find_by_id(notification['product_id'])
        
        enriched_notifications.append({
            'notification': NotificationModel.to_json(notification, user_id),
            'shop': ShopModel.to_json(shop) if shop else None,
            'product': ProductModel.to_json(product) if product else None
        })
    
    return jsonify({
        'notifications': enriched_notifications,
        'count': len(enriched_notifications)
    }), 200


@notifications_bp.route('/unread-count', methods=['GET'])
@jwt_required()
def get_unread_count():
    """
    Get the count of unread notifications.
    """
    user_id = get_jwt_identity()
    
    count = NotificationModel.get_unread_count(user_id)
    
    return jsonify({
        'unread_count': count
    }), 200


@notifications_bp.route('/<notification_id>/read', methods=['POST'])
@jwt_required()
def mark_as_read(notification_id):
    """
    Mark a notification as read.
    """
    user_id = get_jwt_identity()
    
    notification = NotificationModel.find_by_id(notification_id)
    
    if not notification:
        return jsonify({'error': 'Notification not found'}), 404
    
    NotificationModel.mark_as_read(notification_id, user_id)
    
    return jsonify({
        'message': 'Notification marked as read'
    }), 200


@notifications_bp.route('/read-all', methods=['POST'])
@jwt_required()
def mark_all_as_read():
    """
    Mark all notifications as read for the current user.
    """
    user_id = get_jwt_identity()
    
    NotificationModel.mark_all_as_read(user_id)
    
    return jsonify({
        'message': 'All notifications marked as read'
    }), 200
