"""
Bargain routes for TownCart.
Handles bargaining logic and price locking.
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models.product import ProductModel
from app.models.shop import ShopModel
from app.models.price_lock import PriceLockModel
from app.models.bargain_attempt import BargainAttemptModel
from app.services.bargain_service import BargainService

bargain_bp = Blueprint('bargain', __name__)


@bargain_bp.route('/status/<product_id>', methods=['GET'])
@jwt_required()
def get_bargain_status(product_id):
    """
    Get the current bargaining status for a user-product pair.
    
    Returns:
    - Product details
    - Bargain attempt status (remaining attempts, state)
    - Whether product is locked by another user
    - Available actions (can_bargain, can_use_discount, can_lock)
    """
    user_id = get_jwt_identity()
    
    product = ProductModel.find_by_id(product_id)
    
    if not product:
        return jsonify({'error': 'Product not found'}), 404
    
    # Get or create bargain attempt record
    attempt = BargainAttemptModel.get_or_create(
        user_id=user_id,
        product_id=product_id,
        max_attempts=product['max_attempts']
    )
    
    # Check if product is locked by another user
    active_lock = PriceLockModel.find_active_lock(product_id)
    is_locked_by_other = False
    is_locked_by_me = False
    lock_info = None
    
    if active_lock:
        if str(active_lock['user_id']) == user_id:
            is_locked_by_me = True
            lock_info = PriceLockModel.to_json(active_lock)
        else:
            is_locked_by_other = True
    
    # Determine available actions
    can_bargain = (
        attempt['state'] == BargainAttemptModel.STATE_ACTIVE and
        attempt['attempts_remaining'] > 0 and
        not is_locked_by_other
    )
    
    can_use_discount = (
        attempt['state'] == BargainAttemptModel.STATE_EXHAUSTED and
        not is_locked_by_other
    )
    
    can_lock = (
        (attempt['state'] == BargainAttemptModel.STATE_SUCCESS or
         attempt['state'] == BargainAttemptModel.STATE_EXHAUSTED) and
        not is_locked_by_other and
        not is_locked_by_me
    )
    
    can_accept_original = not is_locked_by_other
    
    # Calculate discount price if applicable
    discount_price = None
    if can_use_discount or attempt['state'] == BargainAttemptModel.STATE_EXHAUSTED:
        discount_price = product['original_price'] * (1 - product['discount_percent'] / 100)
    
    return jsonify({
        'product': ProductModel.to_json(product),
        'bargain_status': BargainAttemptModel.to_json(attempt),
        'is_locked_by_other': is_locked_by_other,
        'is_locked_by_me': is_locked_by_me,
        'my_lock': lock_info,
        'actions': {
            'can_accept_original': can_accept_original,
            'can_bargain': can_bargain,
            'can_use_discount': can_use_discount,
            'can_lock': can_lock
        },
        'discount_price': discount_price
    }), 200


@bargain_bp.route('/attempt', methods=['POST'])
@jwt_required()
def submit_bargain_attempt():
    """
    Submit a bargaining attempt.
    
    Expected JSON body:
    {
        "product_id": "...",
        "offered_price": 100.00
    }
    """
    user_id = get_jwt_identity()
    data = request.get_json()
    
    # Validate input
    if not data.get('product_id') or data.get('offered_price') is None:
        return jsonify({'error': 'product_id and offered_price are required'}), 400
    
    product_id = data['product_id']
    offered_price = float(data['offered_price'])
    
    product = ProductModel.find_by_id(product_id)
    
    if not product:
        return jsonify({'error': 'Product not found'}), 404
    
    # Check if product is locked by another user
    active_lock = PriceLockModel.find_active_lock(product_id)
    if active_lock and str(active_lock['user_id']) != user_id:
        return jsonify({'error': 'Product is currently locked by another user'}), 409
    
    # Get bargain attempt record
    attempt = BargainAttemptModel.get_or_create(
        user_id=user_id,
        product_id=product_id,
        max_attempts=product['max_attempts']
    )
    
    # Check if user can still bargain
    if attempt['state'] != BargainAttemptModel.STATE_ACTIVE:
        return jsonify({
            'error': 'Bargaining is no longer available',
            'state': attempt['state']
        }), 400
    
    if attempt['attempts_remaining'] <= 0:
        return jsonify({'error': 'No bargaining attempts remaining'}), 400
    
    # Check if offered price is within range
    is_valid = product['bargain_min'] <= offered_price <= product['bargain_max']
    
    # Record the attempt
    updated_attempt = BargainAttemptModel.record_attempt(
        user_id=user_id,
        product_id=product_id,
        attempted_price=offered_price,
        is_valid=is_valid
    )
    
    response_data = {
        'is_valid': is_valid,
        'offered_price': offered_price,
        'bargain_status': BargainAttemptModel.to_json(updated_attempt),
        'attempts_remaining': updated_attempt['attempts_remaining']
    }
    
    if is_valid:
        response_data['message'] = 'Price accepted! You can now lock this price.'
        response_data['can_lock'] = True
    else:
        if updated_attempt['attempts_remaining'] > 0:
            response_data['message'] = f'Price not accepted. {updated_attempt["attempts_remaining"]} attempts remaining.'
            response_data['hint'] = 'Try a price closer to the original price.'
        else:
            response_data['message'] = 'All bargaining attempts exhausted. Discount is now available.'
            response_data['can_use_discount'] = True
            discount_price = product['original_price'] * (1 - product['discount_percent'] / 100)
            response_data['discount_price'] = discount_price
    
    return jsonify(response_data), 200


@bargain_bp.route('/lock', methods=['POST'])
@jwt_required()
def lock_price():
    """
    Lock a price for a product.
    
    Expected JSON body:
    {
        "product_id": "...",
        "lock_type": "original" | "bargain" | "discount",
        "price": 100.00 (optional for original/discount)
    }
    """
    user_id = get_jwt_identity()
    data = request.get_json()
    
    # Validate input
    if not data.get('product_id') or not data.get('lock_type'):
        return jsonify({'error': 'product_id and lock_type are required'}), 400
    
    product_id = data['product_id']
    lock_type = data['lock_type']
    
    if lock_type not in ['original', 'bargain', 'discount']:
        return jsonify({'error': 'Invalid lock_type'}), 400
    
    product = ProductModel.find_by_id(product_id)
    
    if not product:
        return jsonify({'error': 'Product not found'}), 404
    
    # Check if product is already locked
    active_lock = PriceLockModel.find_active_lock(product_id)
    if active_lock:
        if str(active_lock['user_id']) == user_id:
            return jsonify({
                'error': 'You already have an active lock on this product',
                'lock': PriceLockModel.to_json(active_lock)
            }), 409
        else:
            return jsonify({'error': 'Product is currently locked by another user'}), 409
    
    # Determine the locked price
    if lock_type == 'original':
        locked_price = product['original_price']
    elif lock_type == 'bargain':
        # Get the successful bargain price
        attempt = BargainAttemptModel.find_by_user_product(user_id, product_id)
        if not attempt or attempt['state'] != BargainAttemptModel.STATE_SUCCESS:
            return jsonify({'error': 'No successful bargain price to lock'}), 400
        locked_price = attempt['successful_price']
    elif lock_type == 'discount':
        # Calculate discount price
        attempt = BargainAttemptModel.find_by_user_product(user_id, product_id)
        if not attempt or attempt['state'] != BargainAttemptModel.STATE_EXHAUSTED:
            return jsonify({'error': 'Discount not available. Complete bargaining first.'}), 400
        locked_price = product['original_price'] * (1 - product['discount_percent'] / 100)
    
    # Create the lock
    lock = PriceLockModel.create_lock(
        product_id=product_id,
        user_id=user_id,
        locked_price=locked_price,
        lock_type=lock_type
    )
    
    # Update product lock status
    ProductModel.set_locked(product_id, True, user_id)
    
    # Update bargain attempt state
    BargainAttemptModel.set_state(user_id, product_id, BargainAttemptModel.STATE_LOCKED)
    
    return jsonify({
        'message': 'Price locked successfully',
        'lock': PriceLockModel.to_json(lock),
        'locked_price': locked_price
    }), 201


@bargain_bp.route('/unlock/<product_id>', methods=['POST'])
@jwt_required()
def unlock_price(product_id):
    """
    Release a price lock (user cancels the lock).
    """
    user_id = get_jwt_identity()
    
    # Find user's active lock on this product
    lock = PriceLockModel.find_user_active_lock(user_id, product_id)
    
    if not lock:
        return jsonify({'error': 'No active lock found'}), 404
    
    # Deactivate the lock
    PriceLockModel.deactivate_lock(lock['_id'])
    
    # Update product lock status
    ProductModel.set_locked(product_id, False)
    
    return jsonify({
        'message': 'Price lock released'
    }), 200


@bargain_bp.route('/my-locks', methods=['GET'])
@jwt_required()
def get_my_locks():
    """
    Get all active price locks for the current user.
    """
    user_id = get_jwt_identity()
    
    locks = PriceLockModel.find_user_locks(user_id)
    
    # Enrich with product info
    enriched_locks = []
    for lock in locks:
        product = ProductModel.find_by_id(lock['product_id'])
        shop = ShopModel.find_by_id(product['shop_id']) if product else None
        
        enriched_locks.append({
            'lock': PriceLockModel.to_json(lock),
            'product': ProductModel.to_json(product) if product else None,
            'shop': ShopModel.to_json(shop) if shop else None
        })
    
    return jsonify({
        'locks': enriched_locks,
        'count': len(enriched_locks)
    }), 200
