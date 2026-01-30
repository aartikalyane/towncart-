"""
Notification Service for TownCart.
Handles notification business logic.
"""

from app.models.notification import NotificationModel
from app.models.shop import ShopModel
from app import socketio


class NotificationService:
    """
    Service class for notification operations.
    """
    
    @staticmethod
    def notify_followers(shop_id, notification_type, message, product_id=None):
        """
        Send a notification to all shop followers.
        
        Args:
            shop_id: The shop's ID
            notification_type: Type of notification
            message: Notification message
            product_id: Optional associated product ID
        
        Returns:
            tuple: (success: bool, notification or error message)
        """
        shop = ShopModel.find_by_id(shop_id)
        
        if not shop:
            return False, "Shop not found"
        
        followers = shop.get('followers', [])
        
        if not followers:
            return True, "No followers to notify"
        
        # Create notification
        notification = NotificationModel.create_notification(
            shop_id=shop_id,
            notification_type=notification_type,
            message=message,
            recipients=followers,
            product_id=product_id
        )
        
        # Emit real-time notifications
        NotificationService.emit_to_users(
            user_ids=followers,
            event='new_notification',
            data={
                'notification': NotificationModel.to_json(notification),
                'shop_name': shop['shop_name']
            }
        )
        
        return True, notification
    
    @staticmethod
    def notify_order_update(user_id, shop_id, order_id, status):
        """
        Send an order update notification to a user.
        
        Args:
            user_id: The user's ID
            shop_id: The shop's ID
            order_id: The order's ID
            status: New order status
        
        Returns:
            tuple: (success: bool, notification or error message)
        """
        shop = ShopModel.find_by_id(shop_id)
        
        if not shop:
            return False, "Shop not found"
        
        message = f"Your order at {shop['shop_name']} is now {status}"
        
        # Create notification
        notification = NotificationModel.create_notification(
            shop_id=shop_id,
            notification_type=NotificationModel.TYPE_ORDER_UPDATE,
            message=message,
            recipients=[user_id],
            product_id=None
        )
        
        # Emit real-time notification
        NotificationService.emit_to_users(
            user_ids=[user_id],
            event='order_update',
            data={
                'notification': NotificationModel.to_json(notification),
                'order_id': str(order_id),
                'status': status,
                'shop_name': shop['shop_name']
            }
        )
        
        return True, notification
    
    @staticmethod
    def emit_to_users(user_ids, event, data):
        """
        Emit a Socket.IO event to specific users.
        
        Args:
            user_ids: List of user IDs
            event: Event name
            data: Data to send
        """
        for user_id in user_ids:
            socketio.emit(event, data, room=str(user_id))
    
    @staticmethod
    def get_user_notification_summary(user_id):
        """
        Get a summary of user's notifications.
        
        Args:
            user_id: The user's ID
        
        Returns:
            dict: Notification summary
        """
        unread_count = NotificationModel.get_unread_count(user_id)
        recent = NotificationModel.find_for_user(user_id, limit=5)
        
        return {
            'unread_count': unread_count,
            'recent': [NotificationModel.to_json(n, user_id) for n in recent]
        }
