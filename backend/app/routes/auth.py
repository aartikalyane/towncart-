"""
Authentication routes for TownCart.
Handles user registration and login.
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import (
    create_access_token, 
    jwt_required, 
    get_jwt_identity
)
from app.models.user import UserModel
from app.models.shop import ShopModel

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/register', methods=['POST'])
def register():
    """
    Register a new user.
    
    Expected JSON body:
    {
        "name": "User Name",
        "email": "user@example.com",
        "password": "password123",
        "role": "user" | "shopkeeper"
    }
    """
    # Check if request has JSON data
    if not request.is_json:
        return jsonify({'error': 'Request must be JSON'}), 400
    
    data = request.get_json()
    
    # Validate required fields
    if not data:
        return jsonify({'error': 'Request body is required'}), 400
        
    required_fields = ['name', 'email', 'password', 'role']
    for field in required_fields:
        if not data.get(field):
            return jsonify({'error': f'{field} is required'}), 400
    
    # Validate role
    if data['role'] not in ['user', 'shopkeeper']:
        return jsonify({'error': 'Role must be either "user" or "shopkeeper"'}), 400
    
    # Validate password length
    if len(data['password']) < 6:
        return jsonify({'error': 'Password must be at least 6 characters'}), 400
    
    # Create user
    user = UserModel.create_user(
        name=data['name'],
        email=data['email'],
        password=data['password'],
        role=data['role']
    )
    
    if not user:
        return jsonify({'error': 'Email already registered'}), 409
    
    # Generate access token
    access_token = create_access_token(identity=str(user['_id']))
    
    return jsonify({
        'message': 'Registration successful',
        'user': UserModel.to_json(user),
        'access_token': access_token
    }), 201


@auth_bp.route('/login', methods=['POST'])
def login():
    """
    Login a user.
    
    Expected JSON body:
    {
        "email": "user@example.com",
        "password": "password123"
    }
    """
    # Check if request has JSON data
    if not request.is_json:
        return jsonify({'error': 'Request must be JSON'}), 400
    
    data = request.get_json()
    
    # Validate required fields
    if not data or not data.get('email') or not data.get('password'):
        return jsonify({'error': 'Email and password are required'}), 400
    
    # Find user by email
    user = UserModel.find_by_email(data['email'])
    
    if not user:
        return jsonify({'error': 'Invalid email or password'}), 401
    
    # Verify password
    if not UserModel.verify_password(user['password_hash'], data['password']):
        return jsonify({'error': 'Invalid email or password'}), 401
    
    # Generate access token
    access_token = create_access_token(identity=str(user['_id']))
    
    # Check if shopkeeper has a shop
    shop = None
    if user['role'] == 'shopkeeper':
        shop = ShopModel.find_by_owner(user['_id'])
    
    return jsonify({
        'message': 'Login successful',
        'user': UserModel.to_json(user),
        'access_token': access_token,
        'has_shop': shop is not None,
        'shop': ShopModel.to_json(shop) if shop else None
    }), 200


@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def get_current_user():
    """
    Get the current authenticated user's information.
    """
    user_id = get_jwt_identity()
    user = UserModel.find_by_id(user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    # If shopkeeper, get shop info
    shop = None
    if user['role'] == 'shopkeeper':
        shop = ShopModel.find_by_owner(user['_id'])
    
    return jsonify({
        'user': UserModel.to_json(user),
        'has_shop': shop is not None,
        'shop': ShopModel.to_json(shop) if shop else None
    }), 200


@auth_bp.route('/update', methods=['PUT'])
@jwt_required()
def update_user():
    """
    Update the current user's profile.
    
    Expected JSON body (all fields optional):
    {
        "name": "New Name"
    }
    """
    user_id = get_jwt_identity()
    data = request.get_json()
    
    # Only allow updating certain fields
    allowed_fields = ['name']
    update_data = {k: v for k, v in data.items() if k in allowed_fields and v}
    
    if not update_data:
        return jsonify({'error': 'No valid fields to update'}), 400
    
    success = UserModel.update_user(user_id, update_data)
    
    if not success:
        return jsonify({'error': 'Failed to update user'}), 500
    
    user = UserModel.find_by_id(user_id)
    return jsonify({
        'message': 'Profile updated successfully',
        'user': UserModel.to_json(user)
    }), 200
