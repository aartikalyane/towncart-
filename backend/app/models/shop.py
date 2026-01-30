"""
Shop Model for TownCart.
Handles shop data operations for shopkeepers.
"""

from datetime import datetime
from bson import ObjectId
from app import mongo
from app.config import Config


class ShopModel:
    """
    Shop model class for database operations.
    Each shopkeeper can have one shop with a specific domain.
    """
    
    collection_name = 'shops'
    
    @staticmethod
    def get_collection():
        """Get the shops collection from MongoDB."""
        return mongo.db[ShopModel.collection_name]
    
    @staticmethod
    def create_shop(owner_id, shop_name, domain, address, phone):
        """
        Create a new shop.
        
        Args:
            owner_id: The shopkeeper's user ID
            shop_name: Name of the shop
            domain: Business domain (Grocery, Clothing, etc.)
            address: Shop address
            phone: Contact phone number
        
        Returns:
            dict: Created shop document or None if validation fails
        """
        collection = ShopModel.get_collection()
        
        # Validate domain
        if domain not in Config.DOMAINS:
            return None
        
        # Check if owner already has a shop
        if collection.find_one({'owner_id': ObjectId(owner_id)}):
            return None
        
        shop_doc = {
            'owner_id': ObjectId(owner_id),
            'shop_name': shop_name,
            'domain': domain,
            'address': address,
            'phone': phone,
            'followers': [],  # List of user IDs following this shop
            'is_active': True,
            'created_at': datetime.utcnow()
        }
        
        result = collection.insert_one(shop_doc)
        shop_doc['_id'] = result.inserted_id
        
        return shop_doc
    
    @staticmethod
    def find_by_id(shop_id):
        """Find a shop by its ID."""
        if isinstance(shop_id, str):
            shop_id = ObjectId(shop_id)
        return ShopModel.get_collection().find_one({'_id': shop_id})
    
    @staticmethod
    def find_by_owner(owner_id):
        """Find a shop by its owner's ID."""
        if isinstance(owner_id, str):
            owner_id = ObjectId(owner_id)
        return ShopModel.get_collection().find_one({'owner_id': owner_id})
    
    @staticmethod
    def find_by_domain(domain):
        """
        Find all active shops in a specific domain.
        
        Args:
            domain: Business domain to filter by
        
        Returns:
            list: List of shops in the domain
        """
        return list(ShopModel.get_collection().find({
            'domain': domain,
            'is_active': True
        }))
    
    @staticmethod
    def get_all_shops():
        """Get all active shops."""
        return list(ShopModel.get_collection().find({'is_active': True}))
    
    @staticmethod
    def update_shop(shop_id, update_data):
        """Update shop data."""
        if isinstance(shop_id, str):
            shop_id = ObjectId(shop_id)
        
        result = ShopModel.get_collection().update_one(
            {'_id': shop_id},
            {'$set': update_data}
        )
        return result.modified_count > 0
    
    @staticmethod
    def add_follower(shop_id, user_id):
        """Add a user to the shop's followers list."""
        if isinstance(shop_id, str):
            shop_id = ObjectId(shop_id)
        if isinstance(user_id, str):
            user_id = ObjectId(user_id)
        
        return ShopModel.get_collection().update_one(
            {'_id': shop_id},
            {'$addToSet': {'followers': user_id}}
        )
    
    @staticmethod
    def remove_follower(shop_id, user_id):
        """Remove a user from the shop's followers list."""
        if isinstance(shop_id, str):
            shop_id = ObjectId(shop_id)
        if isinstance(user_id, str):
            user_id = ObjectId(user_id)
        
        return ShopModel.get_collection().update_one(
            {'_id': shop_id},
            {'$pull': {'followers': user_id}}
        )
    
    @staticmethod
    def get_follower_count(shop_id):
        """Get the number of followers for a shop."""
        shop = ShopModel.find_by_id(shop_id)
        if shop:
            return len(shop.get('followers', []))
        return 0
    
    @staticmethod
    def to_json(shop):
        """Convert shop document to JSON-serializable format."""
        if not shop:
            return None
        
        return {
            'id': str(shop['_id']),
            'owner_id': str(shop['owner_id']),
            'shop_name': shop['shop_name'],
            'domain': shop['domain'],
            'address': shop['address'],
            'phone': shop['phone'],
            'followers_count': len(shop.get('followers', [])),
            'is_active': shop.get('is_active', True),
            'created_at': shop['created_at'].isoformat() if shop.get('created_at') else None
        }
