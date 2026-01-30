"""
Lock Service for TownCart.
Handles price lock business logic.
"""

from datetime import datetime
from app.models.price_lock import PriceLockModel
from app.models.product import ProductModel


class LockService:
    """
    Service class for price lock operations.
    """
    
    @staticmethod
    def is_product_locked(product_id, exclude_user_id=None):
        """
        Check if a product is currently locked.
        
        Args:
            product_id: The product's ID
            exclude_user_id: Optional user ID to exclude from check
        
        Returns:
            tuple: (is_locked: bool, lock_info: dict or None)
        """
        active_lock = PriceLockModel.find_active_lock(product_id)
        
        if not active_lock:
            return False, None
        
        if exclude_user_id and str(active_lock['user_id']) == str(exclude_user_id):
            return False, None
        
        return True, PriceLockModel.to_json(active_lock)
    
    @staticmethod
    def get_lock_time_remaining(lock_id):
        """
        Get the remaining time for a lock in seconds.
        
        Args:
            lock_id: The lock's ID
        
        Returns:
            int: Remaining seconds, or 0 if expired
        """
        lock = PriceLockModel.find_by_id(lock_id)
        
        if not lock or not lock.get('is_active'):
            return 0
        
        expires_at = lock.get('expires_at')
        if not expires_at:
            return 0
        
        remaining = (expires_at - datetime.utcnow()).total_seconds()
        return max(0, int(remaining))
    
    @staticmethod
    def cleanup_expired_locks():
        """
        Clean up all expired locks and update product statuses.
        
        Returns:
            int: Number of locks cleaned up
        """
        # Get all expired active locks
        from app import mongo
        
        expired_locks = list(mongo.db.price_locks.find({
            'is_active': True,
            'expires_at': {'$lt': datetime.utcnow()}
        }))
        
        for lock in expired_locks:
            # Deactivate the lock
            PriceLockModel.deactivate_lock(lock['_id'])
            
            # Update product status
            ProductModel.set_locked(lock['product_id'], False)
        
        return len(expired_locks)
    
    @staticmethod
    def extend_lock(lock_id, additional_minutes=15):
        """
        Extend a lock's expiration time.
        
        Args:
            lock_id: The lock's ID
            additional_minutes: Minutes to add
        
        Returns:
            bool: Success status
        """
        from datetime import timedelta
        
        lock = PriceLockModel.find_by_id(lock_id)
        
        if not lock or not lock.get('is_active'):
            return False
        
        new_expiry = lock['expires_at'] + timedelta(minutes=additional_minutes)
        
        from app import mongo
        result = mongo.db.price_locks.update_one(
            {'_id': lock['_id']},
            {'$set': {'expires_at': new_expiry}}
        )
        
        return result.modified_count > 0
