"""
PriceLock Model for TownCart.
Handles price locking when user accepts a price.
"""

from datetime import datetime, timedelta
from bson import ObjectId
from app import mongo
from app.config import Config


class PriceLockModel:
    """
    PriceLock model class for database operations.
    Tracks when a user locks a price on a product.
    """
    
    collection_name = 'price_locks'
    
    @staticmethod
    def get_collection():
        """Get the price_locks collection from MongoDB."""
        return mongo.db[PriceLockModel.collection_name]
    
    @staticmethod
    def create_lock(product_id, user_id, locked_price, lock_type='bargain'):
        """
        Create a new price lock.
        
        Args:
            product_id: The product being locked
            user_id: The user locking the price
            locked_price: The agreed upon price
            lock_type: 'original', 'bargain', or 'discount'
        
        Returns:
            dict: Created lock document
        """
        collection = PriceLockModel.get_collection()
        
        # Calculate expiry time
        expires_at = datetime.utcnow() + timedelta(minutes=Config.PRICE_LOCK_DURATION_MINUTES)
        
        lock_doc = {
            'product_id': ObjectId(product_id),
            'user_id': ObjectId(user_id),
            'locked_price': float(locked_price),
            'lock_type': lock_type,
            'expires_at': expires_at,
            'is_active': True,
            'is_converted': False,  # Whether this lock was converted to an order
            'created_at': datetime.utcnow()
        }
        
        result = collection.insert_one(lock_doc)
        lock_doc['_id'] = result.inserted_id
        
        return lock_doc
    
    @staticmethod
    def find_by_id(lock_id):
        """Find a lock by its ID."""
        if isinstance(lock_id, str):
            lock_id = ObjectId(lock_id)
        return PriceLockModel.get_collection().find_one({'_id': lock_id})
    
    @staticmethod
    def find_active_lock(product_id):
        """
        Find an active lock for a product.
        
        Args:
            product_id: The product's ID
        
        Returns:
            dict: Active lock document or None
        """
        if isinstance(product_id, str):
            product_id = ObjectId(product_id)
        
        return PriceLockModel.get_collection().find_one({
            'product_id': product_id,
            'is_active': True,
            'expires_at': {'$gt': datetime.utcnow()}
        })
    
    @staticmethod
    def find_user_active_lock(user_id, product_id):
        """Find a user's active lock on a specific product."""
        if isinstance(user_id, str):
            user_id = ObjectId(user_id)
        if isinstance(product_id, str):
            product_id = ObjectId(product_id)
        
        return PriceLockModel.get_collection().find_one({
            'user_id': user_id,
            'product_id': product_id,
            'is_active': True,
            'expires_at': {'$gt': datetime.utcnow()}
        })
    
    @staticmethod
    def find_user_locks(user_id):
        """Find all active locks for a user."""
        if isinstance(user_id, str):
            user_id = ObjectId(user_id)
        
        return list(PriceLockModel.get_collection().find({
            'user_id': user_id,
            'is_active': True,
            'expires_at': {'$gt': datetime.utcnow()}
        }))
    
    @staticmethod
    def deactivate_lock(lock_id):
        """Deactivate a lock."""
        if isinstance(lock_id, str):
            lock_id = ObjectId(lock_id)
        
        return PriceLockModel.get_collection().update_one(
            {'_id': lock_id},
            {'$set': {'is_active': False}}
        )
    
    @staticmethod
    def mark_converted(lock_id):
        """Mark a lock as converted to an order."""
        if isinstance(lock_id, str):
            lock_id = ObjectId(lock_id)
        
        return PriceLockModel.get_collection().update_one(
            {'_id': lock_id},
            {'$set': {
                'is_converted': True,
                'is_active': False
            }}
        )
    
    @staticmethod
    def cleanup_expired_locks():
        """
        Clean up expired locks.
        This should be called periodically.
        """
        return PriceLockModel.get_collection().update_many(
            {
                'is_active': True,
                'expires_at': {'$lt': datetime.utcnow()}
            },
            {'$set': {'is_active': False}}
        )
    
    @staticmethod
    def to_json(lock):
        """Convert lock document to JSON-serializable format."""
        if not lock:
            return None
        
        return {
            'id': str(lock['_id']),
            'product_id': str(lock['product_id']),
            'user_id': str(lock['user_id']),
            'locked_price': lock['locked_price'],
            'lock_type': lock['lock_type'],
            'expires_at': lock['expires_at'].isoformat() if lock.get('expires_at') else None,
            'is_active': lock.get('is_active', True),
            'is_converted': lock.get('is_converted', False),
            'created_at': lock['created_at'].isoformat() if lock.get('created_at') else None
        }
