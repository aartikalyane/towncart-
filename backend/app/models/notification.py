"""
Notification Model for TownCart.
Handles notifications sent by shopkeepers to followers.
"""

from datetime import datetime
from bson import ObjectId
from app import mongo


class NotificationModel:
    """
    Notification model class for database operations.
    Shopkeepers can send notifications to their followers.
    """
    
    collection_name = 'notifications'
    
    # Notification type constants
    TYPE_NEW_PRODUCT = 'new_product'
    TYPE_DISCOUNT = 'discount'
    TYPE_BARGAIN_OFFER = 'bargain_offer'
    TYPE_ORDER_UPDATE = 'order_update'
    TYPE_GENERAL = 'general'
    
    @staticmethod
    def get_collection():
        """Get the notifications collection from MongoDB."""
        return mongo.db[NotificationModel.collection_name]
    
    @staticmethod
    def create_notification(shop_id, notification_type, message, recipients, product_id=None):
        """
        Create a new notification.
        
        Args:
            shop_id: The shop sending the notification
            notification_type: Type of notification
            message: Notification message
            recipients: List of user IDs to receive notification
            product_id: Optional associated product ID
        
        Returns:
            dict: Created notification document
        """
        collection = NotificationModel.get_collection()
        
        notification_doc = {
            'shop_id': ObjectId(shop_id),
            'type': notification_type,
            'message': message,
            'product_id': ObjectId(product_id) if product_id else None,
            'recipients': [ObjectId(uid) if isinstance(uid, str) else uid for uid in recipients],
            'read_by': [],  # Track who has read the notification
            'created_at': datetime.utcnow()
        }
        
        result = collection.insert_one(notification_doc)
        notification_doc['_id'] = result.inserted_id
        
        return notification_doc
    
    @staticmethod
    def find_by_id(notification_id):
        """Find a notification by its ID."""
        if isinstance(notification_id, str):
            notification_id = ObjectId(notification_id)
        return NotificationModel.get_collection().find_one({'_id': notification_id})
    
    @staticmethod
    def find_for_user(user_id, limit=50):
        """
        Find all notifications for a user.
        
        Args:
            user_id: The user's ID
            limit: Maximum number of notifications to return
        
        Returns:
            list: List of notifications
        """
        if isinstance(user_id, str):
            user_id = ObjectId(user_id)
        
        return list(NotificationModel.get_collection().find({
            'recipients': user_id
        }).sort('created_at', -1).limit(limit))
    
    @staticmethod
    def find_unread_for_user(user_id):
        """Find unread notifications for a user."""
        if isinstance(user_id, str):
            user_id = ObjectId(user_id)
        
        return list(NotificationModel.get_collection().find({
            'recipients': user_id,
            'read_by': {'$ne': user_id}
        }).sort('created_at', -1))
    
    @staticmethod
    def mark_as_read(notification_id, user_id):
        """Mark a notification as read by a user."""
        if isinstance(notification_id, str):
            notification_id = ObjectId(notification_id)
        if isinstance(user_id, str):
            user_id = ObjectId(user_id)
        
        return NotificationModel.get_collection().update_one(
            {'_id': notification_id},
            {'$addToSet': {'read_by': user_id}}
        )
    
    @staticmethod
    def mark_all_as_read(user_id):
        """Mark all notifications as read for a user."""
        if isinstance(user_id, str):
            user_id = ObjectId(user_id)
        
        return NotificationModel.get_collection().update_many(
            {'recipients': user_id},
            {'$addToSet': {'read_by': user_id}}
        )
    
    @staticmethod
    def get_unread_count(user_id):
        """Get count of unread notifications for a user."""
        if isinstance(user_id, str):
            user_id = ObjectId(user_id)
        
        return NotificationModel.get_collection().count_documents({
            'recipients': user_id,
            'read_by': {'$ne': user_id}
        })
    
    @staticmethod
    def to_json(notification, user_id=None):
        """
        Convert notification document to JSON-serializable format.
        
        Args:
            notification: Notification document
            user_id: Optional user ID to check read status
        """
        if not notification:
            return None
        
        is_read = False
        if user_id:
            if isinstance(user_id, str):
                user_id = ObjectId(user_id)
            is_read = user_id in notification.get('read_by', [])
        
        return {
            'id': str(notification['_id']),
            'shop_id': str(notification['shop_id']),
            'type': notification['type'],
            'message': notification['message'],
            'product_id': str(notification['product_id']) if notification.get('product_id') else None,
            'is_read': is_read,
            'created_at': notification['created_at'].isoformat() if notification.get('created_at') else None
        }
