"""
Order Model for TownCart.
Handles order data after a user confirms a locked price.
"""

from datetime import datetime
from bson import ObjectId
from app import mongo


class OrderModel:
    """
    Order model class for database operations.
    Orders are created after a user locks a price and confirms.
    """
    
    collection_name = 'orders'
    
    # Order status constants
    STATUS_PENDING = 'pending'
    STATUS_CONFIRMED = 'confirmed'
    STATUS_PREPARING = 'preparing'
    STATUS_READY = 'ready'
    STATUS_COMPLETED = 'completed'
    STATUS_CANCELLED = 'cancelled'
    
    # Delivery type constants
    DELIVERY_PICKUP = 'pickup'
    DELIVERY_DELIVERY = 'delivery'
    
    @staticmethod
    def get_collection():
        """Get the orders collection from MongoDB."""
        return mongo.db[OrderModel.collection_name]
    
    @staticmethod
    def create_order(user_id, shop_id, product_id, final_price, delivery_type, 
                     lock_id=None, quantity=1):
        """
        Create a new order.
        
        Args:
            user_id: The customer's ID
            shop_id: The shop's ID
            product_id: The product's ID
            final_price: The final agreed price
            delivery_type: 'pickup' or 'delivery'
            lock_id: Associated price lock ID
            quantity: Number of items
        
        Returns:
            dict: Created order document
        """
        collection = OrderModel.get_collection()
        
        order_doc = {
            'user_id': ObjectId(user_id),
            'shop_id': ObjectId(shop_id),
            'product_id': ObjectId(product_id),
            'lock_id': ObjectId(lock_id) if lock_id else None,
            'final_price': float(final_price),
            'quantity': int(quantity),
            'total_amount': float(final_price) * int(quantity),
            'delivery_type': delivery_type,
            'status': OrderModel.STATUS_PENDING,
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        
        result = collection.insert_one(order_doc)
        order_doc['_id'] = result.inserted_id
        
        return order_doc
    
    @staticmethod
    def find_by_id(order_id):
        """Find an order by its ID."""
        if isinstance(order_id, str):
            order_id = ObjectId(order_id)
        return OrderModel.get_collection().find_one({'_id': order_id})
    
    @staticmethod
    def find_by_user(user_id):
        """Find all orders for a user."""
        if isinstance(user_id, str):
            user_id = ObjectId(user_id)
        return list(OrderModel.get_collection().find(
            {'user_id': user_id}
        ).sort('created_at', -1))
    
    @staticmethod
    def find_by_shop(shop_id):
        """Find all orders for a shop."""
        if isinstance(shop_id, str):
            shop_id = ObjectId(shop_id)
        return list(OrderModel.get_collection().find(
            {'shop_id': shop_id}
        ).sort('created_at', -1))
    
    @staticmethod
    def find_by_status(shop_id, status):
        """Find orders for a shop with specific status."""
        if isinstance(shop_id, str):
            shop_id = ObjectId(shop_id)
        return list(OrderModel.get_collection().find({
            'shop_id': shop_id,
            'status': status
        }).sort('created_at', -1))
    
    @staticmethod
    def update_status(order_id, status):
        """Update the status of an order."""
        if isinstance(order_id, str):
            order_id = ObjectId(order_id)
        
        return OrderModel.get_collection().update_one(
            {'_id': order_id},
            {'$set': {
                'status': status,
                'updated_at': datetime.utcnow()
            }}
        )
    
    @staticmethod
    def to_json(order):
        """Convert order document to JSON-serializable format."""
        if not order:
            return None
        
        return {
            'id': str(order['_id']),
            'user_id': str(order['user_id']),
            'shop_id': str(order['shop_id']),
            'product_id': str(order['product_id']),
            'lock_id': str(order['lock_id']) if order.get('lock_id') else None,
            'final_price': order['final_price'],
            'quantity': order.get('quantity', 1),
            'total_amount': order.get('total_amount', order['final_price']),
            'delivery_type': order['delivery_type'],
            'status': order['status'],
            'created_at': order['created_at'].isoformat() if order.get('created_at') else None,
            'updated_at': order['updated_at'].isoformat() if order.get('updated_at') else None
        }
