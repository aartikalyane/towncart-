"""
Order routes for TownCart.
Handles order creation and management.
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models.order import OrderModel
from app.models.product import ProductModel
from app.models.shop import ShopModel
from app.models.price_lock import PriceLockModel
from app.models.user import UserModel

orders_bp = Blueprint('orders', __name__)


@orders_bp.route('', methods=['POST'])
@jwt_required()
def create_order():
    """
    Create a new order from a locked price.
    
    Expected JSON body:
    {
        "lock_id": "...",
        "delivery_type": "pickup" | "delivery",
        "quantity": 1 (optional)
    }
    """
    user_id = get_jwt_identity()
    data = request.get_json()
    
    # Validate input
    if not data.get('lock_id') or not data.get('delivery_type'):
        return jsonify({'error': 'lock_id and delivery_type are required'}), 400
    
    if data['delivery_type'] not in [OrderModel.DELIVERY_PICKUP, OrderModel.DELIVERY_DELIVERY]:
        return jsonify({'error': 'delivery_type must be "pickup" or "delivery"'}), 400
    
    # Get the lock
    lock = PriceLockModel.find_by_id(data['lock_id'])
    
    if not lock:
        return jsonify({'error': 'Price lock not found'}), 404
    
    if str(lock['user_id']) != user_id:
        return jsonify({'error': 'This lock does not belong to you'}), 403
    
    if not lock.get('is_active'):
        return jsonify({'error': 'This lock is no longer active'}), 400
    
    if lock.get('is_converted'):
        return jsonify({'error': 'This lock has already been converted to an order'}), 400
    
    # Get product and shop
    product = ProductModel.find_by_id(lock['product_id'])
    if not product:
        return jsonify({'error': 'Product not found'}), 404
    
    shop = ShopModel.find_by_id(product['shop_id'])
    
    # Create the order
    order = OrderModel.create_order(
        user_id=user_id,
        shop_id=str(product['shop_id']),
        product_id=str(lock['product_id']),
        final_price=lock['locked_price'],
        delivery_type=data['delivery_type'],
        lock_id=str(lock['_id']),
        quantity=int(data.get('quantity', 1))
    )
    
    # Mark the lock as converted
    PriceLockModel.mark_converted(lock['_id'])
    
    # Release the product lock
    ProductModel.set_locked(lock['product_id'], False)
    
    return jsonify({
        'message': 'Order created successfully',
        'order': OrderModel.to_json(order),
        'product': ProductModel.to_json(product),
        'shop': ShopModel.to_json(shop)
    }), 201


@orders_bp.route('', methods=['GET'])
@jwt_required()
def get_orders():
    """
    Get orders for the current user.
    For customers: returns their orders
    For shopkeepers: returns orders for their shop
    """
    user_id = get_jwt_identity()
    user = UserModel.find_by_id(user_id)
    
    if user['role'] == 'shopkeeper':
        # Get shop's orders
        shop = ShopModel.find_by_owner(user_id)
        if not shop:
            return jsonify({'error': 'You have not created a shop yet'}), 404
        
        orders = OrderModel.find_by_shop(shop['_id'])
    else:
        # Get user's orders
        orders = OrderModel.find_by_user(user_id)
    
    # Enrich orders with product and shop info
    enriched_orders = []
    for order in orders:
        product = ProductModel.find_by_id(order['product_id'])
        shop = ShopModel.find_by_id(order['shop_id'])
        customer = UserModel.find_by_id(order['user_id'])
        
        enriched_orders.append({
            'order': OrderModel.to_json(order),
            'product': ProductModel.to_json(product) if product else None,
            'shop': ShopModel.to_json(shop) if shop else None,
            'customer_name': customer['name'] if customer else 'Unknown'
        })
    
    return jsonify({
        'orders': enriched_orders,
        'count': len(enriched_orders)
    }), 200


@orders_bp.route('/<order_id>', methods=['GET'])
@jwt_required()
def get_order(order_id):
    """
    Get a specific order.
    """
    user_id = get_jwt_identity()
    user = UserModel.find_by_id(user_id)
    
    order = OrderModel.find_by_id(order_id)
    
    if not order:
        return jsonify({'error': 'Order not found'}), 404
    
    # Verify access
    if user['role'] == 'shopkeeper':
        shop = ShopModel.find_by_owner(user_id)
        if not shop or str(order['shop_id']) != str(shop['_id']):
            return jsonify({'error': 'Access denied'}), 403
    else:
        if str(order['user_id']) != user_id:
            return jsonify({'error': 'Access denied'}), 403
    
    # Get product and shop info
    product = ProductModel.find_by_id(order['product_id'])
    shop = ShopModel.find_by_id(order['shop_id'])
    customer = UserModel.find_by_id(order['user_id'])
    
    return jsonify({
        'order': OrderModel.to_json(order),
        'product': ProductModel.to_json(product) if product else None,
        'shop': ShopModel.to_json(shop) if shop else None,
        'customer_name': customer['name'] if customer else 'Unknown'
    }), 200


@orders_bp.route('/<order_id>', methods=['PATCH'])
@jwt_required()
def update_order_status(order_id):
    """
    Update an order's status (shopkeeper only).
    
    Expected JSON body:
    {
        "status": "confirmed" | "preparing" | "ready" | "completed" | "cancelled"
    }
    """
    user_id = get_jwt_identity()
    user = UserModel.find_by_id(user_id)
    
    if user['role'] != 'shopkeeper':
        return jsonify({'error': 'Only shopkeepers can update order status'}), 403
    
    order = OrderModel.find_by_id(order_id)
    
    if not order:
        return jsonify({'error': 'Order not found'}), 404
    
    # Verify ownership
    shop = ShopModel.find_by_owner(user_id)
    if not shop or str(order['shop_id']) != str(shop['_id']):
        return jsonify({'error': 'This order is not for your shop'}), 403
    
    data = request.get_json()
    
    if not data.get('status'):
        return jsonify({'error': 'status is required'}), 400
    
    valid_statuses = [
        OrderModel.STATUS_CONFIRMED,
        OrderModel.STATUS_PREPARING,
        OrderModel.STATUS_READY,
        OrderModel.STATUS_COMPLETED,
        OrderModel.STATUS_CANCELLED
    ]
    
    if data['status'] not in valid_statuses:
        return jsonify({
            'error': f'Invalid status. Valid options: {", ".join(valid_statuses)}'
        }), 400
    
    OrderModel.update_status(order_id, data['status'])
    
    updated_order = OrderModel.find_by_id(order_id)
    
    return jsonify({
        'message': 'Order status updated',
        'order': OrderModel.to_json(updated_order)
    }), 200


@orders_bp.route('/status/<status>', methods=['GET'])
@jwt_required()
def get_orders_by_status(status):
    """
    Get orders filtered by status (shopkeeper only).
    """
    user_id = get_jwt_identity()
    user = UserModel.find_by_id(user_id)
    
    if user['role'] != 'shopkeeper':
        return jsonify({'error': 'Only shopkeepers can filter orders by status'}), 403
    
    shop = ShopModel.find_by_owner(user_id)
    if not shop:
        return jsonify({'error': 'You have not created a shop yet'}), 404
    
    orders = OrderModel.find_by_status(shop['_id'], status)
    
    # Enrich orders
    enriched_orders = []
    for order in orders:
        product = ProductModel.find_by_id(order['product_id'])
        customer = UserModel.find_by_id(order['user_id'])
        
        enriched_orders.append({
            'order': OrderModel.to_json(order),
            'product': ProductModel.to_json(product) if product else None,
            'customer_name': customer['name'] if customer else 'Unknown'
        })
    
    return jsonify({
        'orders': enriched_orders,
        'status': status,
        'count': len(enriched_orders)
    }), 200
