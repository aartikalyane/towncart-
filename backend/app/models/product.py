"""
Product Model for TownCart.
Handles product data operations including bargaining configuration.
"""

from datetime import datetime
from bson import ObjectId
from app import mongo


class ProductModel:
    """
    Product model class for database operations.
    Products belong to shops and inherit the shop's domain.
    """
    
    collection_name = 'products'
    
    @staticmethod
    def get_collection():
        """Get the products collection from MongoDB."""
        return mongo.db[ProductModel.collection_name]
    
    @staticmethod
    def create_product(shop_id, name, image, original_price, bargain_min, 
                       bargain_max, max_attempts=3, discount_percent=5):
        """
        Create a new product.
        
        Args:
            shop_id: The shop's ID this product belongs to
            name: Product name
            image: Image filename/path
            original_price: Original selling price
            bargain_min: Minimum acceptable bargain price
            bargain_max: Maximum acceptable bargain price
            max_attempts: Maximum bargaining attempts allowed
            discount_percent: Discount percentage after bargain fails
        
        Returns:
            dict: Created product document
        """
        collection = ProductModel.get_collection()
        
        product_doc = {
            'shop_id': ObjectId(shop_id),
            'name': name,
            'image': image,
            'original_price': float(original_price),
            'bargain_min': float(bargain_min),
            'bargain_max': float(bargain_max),
            'max_attempts': int(max_attempts),
            'discount_percent': float(discount_percent),
            'is_locked': False,  # Whether product is currently price-locked
            'locked_by': None,  # User ID who locked the price
            'is_active': True,
            'created_at': datetime.utcnow()
        }
        
        result = collection.insert_one(product_doc)
        product_doc['_id'] = result.inserted_id
        
        return product_doc
    
    @staticmethod
    def find_by_id(product_id):
        """Find a product by its ID."""
        if isinstance(product_id, str):
            product_id = ObjectId(product_id)
        return ProductModel.get_collection().find_one({'_id': product_id})
    
    @staticmethod
    def find_by_shop(shop_id):
        """
        Find all active products for a shop.
        
        Args:
            shop_id: The shop's ID
        
        Returns:
            list: List of products
        """
        if isinstance(shop_id, str):
            shop_id = ObjectId(shop_id)
        return list(ProductModel.get_collection().find({
            'shop_id': shop_id,
            'is_active': True
        }))
    
    @staticmethod
    def update_product(product_id, update_data):
        """Update product data."""
        if isinstance(product_id, str):
            product_id = ObjectId(product_id)
        
        result = ProductModel.get_collection().update_one(
            {'_id': product_id},
            {'$set': update_data}
        )
        return result.modified_count > 0
    
    @staticmethod
    def set_locked(product_id, is_locked, locked_by=None):
        """
        Set the lock status of a product.
        
        Args:
            product_id: Product's ID
            is_locked: Boolean lock status
            locked_by: User ID who locked it (None to clear)
        """
        if isinstance(product_id, str):
            product_id = ObjectId(product_id)
        if locked_by and isinstance(locked_by, str):
            locked_by = ObjectId(locked_by)
        
        return ProductModel.get_collection().update_one(
            {'_id': product_id},
            {'$set': {
                'is_locked': is_locked,
                'locked_by': locked_by
            }}
        )
    
    @staticmethod
    def delete_product(product_id):
        """Soft delete a product (set inactive)."""
        return ProductModel.update_product(product_id, {'is_active': False})
    
    @staticmethod
    def to_json(product):
        """Convert product document to JSON-serializable format."""
        if not product:
            return None
        
        return {
            'id': str(product['_id']),
            'shop_id': str(product['shop_id']),
            'name': product['name'],
            'image': product['image'],
            'original_price': product['original_price'],
            'bargain_min': product['bargain_min'],
            'bargain_max': product['bargain_max'],
            'max_attempts': product['max_attempts'],
            'discount_percent': product['discount_percent'],
            'is_locked': product.get('is_locked', False),
            'locked_by': str(product['locked_by']) if product.get('locked_by') else None,
            'is_active': product.get('is_active', True),
            'created_at': product['created_at'].isoformat() if product.get('created_at') else None
        }
