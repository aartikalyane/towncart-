"""
Shop routes for TownCart.
Handles shop management and domain browsing.
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models.shop import ShopModel
from app.models.user import UserModel
from app.config import Config

shops_bp = Blueprint('shops', __name__)


@shops_bp.route('/domains', methods=['GET'])
def get_domains():
    """
    Get all available business domains.
    """
    return jsonify({
        'domains': Config.DOMAINS
    }), 200


@shops_bp.route('/domain/<domain>', methods=['GET'])
def get_shops_by_domain(domain):
    """
    Get all shops in a specific domain.
    """
    if domain not in Config.DOMAINS:
        return jsonify({'error': 'Invalid domain'}), 400
    
    shops = ShopModel.find_by_domain(domain)
    
    return jsonify({
        'domain': domain,
        'shops': [ShopModel.to_json(shop) for shop in shops],
        'count': len(shops)
    }), 200


@shops_bp.route('', methods=['POST'])
@jwt_required()
def create_shop():
    """
    Create a new shop (shopkeeper only).
    
    Expected JSON body:
    {
        "shop_name": "My Shop",
        "domain": "Grocery",
        "address": "123 Main St",
        "phone": "1234567890"
    }
    """
    user_id = get_jwt_identity()
    user = UserModel.find_by_id(user_id)
    
    # Verify user is a shopkeeper
    if user['role'] != 'shopkeeper':
        return jsonify({'error': 'Only shopkeepers can create shops'}), 403
    
    data = request.get_json()
    
    # Validate required fields
    required_fields = ['shop_name', 'domain', 'address', 'phone']
    for field in required_fields:
        if not data.get(field):
            return jsonify({'error': f'{field} is required'}), 400
    
    # Validate domain
    if data['domain'] not in Config.DOMAINS:
        return jsonify({'error': f'Invalid domain. Choose from: {", ".join(Config.DOMAINS)}'}), 400
    
    # Create shop
    shop = ShopModel.create_shop(
        owner_id=user_id,
        shop_name=data['shop_name'],
        domain=data['domain'],
        address=data['address'],
        phone=data['phone']
    )
    
    if not shop:
        return jsonify({'error': 'You already have a shop or invalid domain'}), 409
    
    # Update user's has_shop flag
    UserModel.update_user(user_id, {'has_shop': True})
    
    return jsonify({
        'message': 'Shop created successfully',
        'shop': ShopModel.to_json(shop)
    }), 201


@shops_bp.route('/<shop_id>', methods=['GET'])
def get_shop(shop_id):
    """
    Get a specific shop's details.
    """
    shop = ShopModel.find_by_id(shop_id)
    
    if not shop:
        return jsonify({'error': 'Shop not found'}), 404
    
    # Get owner info
    owner = UserModel.find_by_id(shop['owner_id'])
    
    return jsonify({
        'shop': ShopModel.to_json(shop),
        'owner_name': owner['name'] if owner else 'Unknown'
    }), 200


@shops_bp.route('/<shop_id>', methods=['PUT'])
@jwt_required()
def update_shop(shop_id):
    """
    Update a shop's details (owner only).
    """
    user_id = get_jwt_identity()
    shop = ShopModel.find_by_id(shop_id)
    
    if not shop:
        return jsonify({'error': 'Shop not found'}), 404
    
    # Verify ownership
    if str(shop['owner_id']) != user_id:
        return jsonify({'error': 'You do not own this shop'}), 403
    
    data = request.get_json()
    
    # Only allow updating certain fields (domain cannot be changed)
    allowed_fields = ['shop_name', 'address', 'phone']
    update_data = {k: v for k, v in data.items() if k in allowed_fields and v}
    
    if not update_data:
        return jsonify({'error': 'No valid fields to update'}), 400
    
    ShopModel.update_shop(shop_id, update_data)
    
    updated_shop = ShopModel.find_by_id(shop_id)
    return jsonify({
        'message': 'Shop updated successfully',
        'shop': ShopModel.to_json(updated_shop)
    }), 200


@shops_bp.route('/<shop_id>/follow', methods=['POST'])
@jwt_required()
def follow_shop(shop_id):
    """
    Follow a shop.
    """
    user_id = get_jwt_identity()
    user = UserModel.find_by_id(user_id)
    
    # Users can follow, shopkeepers cannot
    if user['role'] != 'user':
        return jsonify({'error': 'Only customers can follow shops'}), 403
    
    shop = ShopModel.find_by_id(shop_id)
    
    if not shop:
        return jsonify({'error': 'Shop not found'}), 404
    
    # Add to both user's followed_shops and shop's followers
    UserModel.add_followed_shop(user_id, shop_id)
    ShopModel.add_follower(shop_id, user_id)
    
    return jsonify({
        'message': f'Now following {shop["shop_name"]}',
        'shop_id': shop_id
    }), 200


@shops_bp.route('/<shop_id>/follow', methods=['DELETE'])
@jwt_required()
def unfollow_shop(shop_id):
    """
    Unfollow a shop.
    """
    user_id = get_jwt_identity()
    
    shop = ShopModel.find_by_id(shop_id)
    
    if not shop:
        return jsonify({'error': 'Shop not found'}), 404
    
    # Remove from both lists
    UserModel.remove_followed_shop(user_id, shop_id)
    ShopModel.remove_follower(shop_id, user_id)
    
    return jsonify({
        'message': f'Unfollowed {shop["shop_name"]}',
        'shop_id': shop_id
    }), 200


@shops_bp.route('/<shop_id>/followers', methods=['GET'])
@jwt_required()
def get_followers(shop_id):
    """
    Get followers count for a shop.
    """
    shop = ShopModel.find_by_id(shop_id)
    
    if not shop:
        return jsonify({'error': 'Shop not found'}), 404
    
    return jsonify({
        'shop_id': shop_id,
        'followers_count': len(shop.get('followers', []))
    }), 200


@shops_bp.route('/my-shop', methods=['GET'])
@jwt_required()
def get_my_shop():
    """
    Get the current shopkeeper's shop.
    """
    user_id = get_jwt_identity()
    user = UserModel.find_by_id(user_id)
    
    if user['role'] != 'shopkeeper':
        return jsonify({'error': 'Only shopkeepers have shops'}), 403
    
    shop = ShopModel.find_by_owner(user_id)
    
    if not shop:
        return jsonify({'error': 'You have not created a shop yet', 'has_shop': False}), 404
    
    return jsonify({
        'shop': ShopModel.to_json(shop),
        'has_shop': True
    }), 200


@shops_bp.route('/followed', methods=['GET'])
@jwt_required()
def get_followed_shops():
    """
    Get all shops followed by the current user.
    """
    user_id = get_jwt_identity()
    user = UserModel.find_by_id(user_id)
    
    followed_shops = []
    for shop_id in user.get('followed_shops', []):
        shop = ShopModel.find_by_id(shop_id)
        if shop:
            followed_shops.append(ShopModel.to_json(shop))
    
    return jsonify({
        'shops': followed_shops,
        'count': len(followed_shops)
    }), 200
