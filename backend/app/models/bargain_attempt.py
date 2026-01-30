"""
BargainAttempt Model for TownCart.
Tracks bargaining attempts per user per product.
"""

from datetime import datetime
from bson import ObjectId
from app import mongo


class BargainAttemptModel:
    """
    BargainAttempt model class for database operations.
    Tracks the state of bargaining for each user-product pair.
    """
    
    collection_name = 'bargain_attempts'
    
    # Bargain state constants
    STATE_ACTIVE = 'active'          # User can still bargain
    STATE_SUCCESS = 'success'        # User got a valid price
    STATE_EXHAUSTED = 'exhausted'    # All attempts used, discount available
    STATE_LOCKED = 'locked'          # Price has been locked
    
    @staticmethod
    def get_collection():
        """Get the bargain_attempts collection from MongoDB."""
        return mongo.db[BargainAttemptModel.collection_name]
    
    @staticmethod
    def get_or_create(user_id, product_id, max_attempts):
        """
        Get existing bargain attempt record or create a new one.
        
        Args:
            user_id: The user's ID
            product_id: The product's ID
            max_attempts: Maximum attempts allowed for this product
        
        Returns:
            dict: Bargain attempt document
        """
        collection = BargainAttemptModel.get_collection()
        
        if isinstance(user_id, str):
            user_id = ObjectId(user_id)
        if isinstance(product_id, str):
            product_id = ObjectId(product_id)
        
        # Try to find existing record
        record = collection.find_one({
            'user_id': user_id,
            'product_id': product_id
        })
        
        if record:
            return record
        
        # Create new record
        doc = {
            'user_id': user_id,
            'product_id': product_id,
            'attempts_remaining': max_attempts,
            'max_attempts': max_attempts,
            'attempts_made': [],  # History of attempted prices
            'state': BargainAttemptModel.STATE_ACTIVE,
            'successful_price': None,  # Price that was accepted
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        
        result = collection.insert_one(doc)
        doc['_id'] = result.inserted_id
        
        return doc
    
    @staticmethod
    def find_by_user_product(user_id, product_id):
        """Find bargain attempt record for a user-product pair."""
        if isinstance(user_id, str):
            user_id = ObjectId(user_id)
        if isinstance(product_id, str):
            product_id = ObjectId(product_id)
        
        return BargainAttemptModel.get_collection().find_one({
            'user_id': user_id,
            'product_id': product_id
        })
    
    @staticmethod
    def record_attempt(user_id, product_id, attempted_price, is_valid):
        """
        Record a bargaining attempt.
        
        Args:
            user_id: The user's ID
            product_id: The product's ID
            attempted_price: The price the user offered
            is_valid: Whether the price was within range
        
        Returns:
            dict: Updated bargain attempt document
        """
        collection = BargainAttemptModel.get_collection()
        
        if isinstance(user_id, str):
            user_id = ObjectId(user_id)
        if isinstance(product_id, str):
            product_id = ObjectId(product_id)
        
        # Add attempt to history and decrement remaining
        attempt_record = {
            'price': float(attempted_price),
            'is_valid': is_valid,
            'timestamp': datetime.utcnow()
        }
        
        update_data = {
            '$push': {'attempts_made': attempt_record},
            '$inc': {'attempts_remaining': -1},
            '$set': {'updated_at': datetime.utcnow()}
        }
        
        if is_valid:
            update_data['$set']['state'] = BargainAttemptModel.STATE_SUCCESS
            update_data['$set']['successful_price'] = float(attempted_price)
        
        collection.update_one(
            {'user_id': user_id, 'product_id': product_id},
            update_data
        )
        
        # Get updated record to check if exhausted
        record = collection.find_one({
            'user_id': user_id,
            'product_id': product_id
        })
        
        # If attempts exhausted and not successful, mark as exhausted
        if record['attempts_remaining'] <= 0 and record['state'] == BargainAttemptModel.STATE_ACTIVE:
            collection.update_one(
                {'_id': record['_id']},
                {'$set': {'state': BargainAttemptModel.STATE_EXHAUSTED}}
            )
            record['state'] = BargainAttemptModel.STATE_EXHAUSTED
        
        return record
    
    @staticmethod
    def set_state(user_id, product_id, state):
        """Update the state of a bargain attempt."""
        if isinstance(user_id, str):
            user_id = ObjectId(user_id)
        if isinstance(product_id, str):
            product_id = ObjectId(product_id)
        
        return BargainAttemptModel.get_collection().update_one(
            {'user_id': user_id, 'product_id': product_id},
            {'$set': {
                'state': state,
                'updated_at': datetime.utcnow()
            }}
        )
    
    @staticmethod
    def to_json(attempt):
        """Convert bargain attempt document to JSON-serializable format."""
        if not attempt:
            return None
        
        return {
            'id': str(attempt['_id']),
            'user_id': str(attempt['user_id']),
            'product_id': str(attempt['product_id']),
            'attempts_remaining': attempt['attempts_remaining'],
            'max_attempts': attempt['max_attempts'],
            'attempts_made': [
                {
                    'price': a['price'],
                    'is_valid': a['is_valid'],
                    'timestamp': a['timestamp'].isoformat()
                }
                for a in attempt.get('attempts_made', [])
            ],
            'state': attempt['state'],
            'successful_price': attempt.get('successful_price'),
            'created_at': attempt['created_at'].isoformat() if attempt.get('created_at') else None
        }
