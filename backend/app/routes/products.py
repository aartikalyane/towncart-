"""
Product routes for TownCart.
Handles product CRUD operations.
"""

import os
from flask import Blueprint, request, jsonify, current_app, send_from_directory
from flask_jwt_extended import jwt_required, get_jwt_identity
from werkzeug.utils import secure_filename
from app.models.product import ProductModel
from app.models.shop import ShopModel
from app.models.user import UserModel
from app.config import Config

products_bp = Blueprint('products', __name__)


def allowed_file(filename):
    """Check if file extension is allowed."""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS


@products_bp.route('/shop/<shop_id>', methods=['GET'])
def get_shop_products(shop_id):
    """
    Get all products for a shop.
    """
    shop = ShopModel.find_by_id(shop_id)
    
    if not shop:
        return jsonify({'error': 'Shop not found'}), 404
    
    products = ProductModel.find_by_shop(shop_id)
    
    return jsonify({
        'shop': ShopModel.to_json(shop),
        'products': [ProductModel.to_json(p) for p in products],
        'count': len(products)
    }), 200


@products_bp.route('/<product_id>', methods=['GET'])
def get_product(product_id):
    """
    Get a specific product's details.
    """
    product = ProductModel.find_by_id(product_id)
    
    if not product:
        return jsonify({'error': 'Product not found'}), 404
    
    # Get shop info
    shop = ShopModel.find_by_id(product['shop_id'])
    
    return jsonify({
        'product': ProductModel.to_json(product),
        'shop': ShopModel.to_json(shop) if shop else None
    }), 200


@products_bp.route('', methods=['POST'])
@jwt_required()
def create_product():
    """
    Create a new product (shopkeeper only).
    
    Expected form data:
    - name: Product name
    - original_price: Original selling price
    - bargain_min: Minimum acceptable bargain price
    - bargain_max: Maximum acceptable bargain price
    - max_attempts: Maximum bargaining attempts (optional, default 3)
    - discount_percent: Discount percentage (optional, default 5)
    - image: Product image file
    """
    user_id = get_jwt_identity()
    user = UserModel.find_by_id(user_id)
    
    # Verify user is a shopkeeper
    if user['role'] != 'shopkeeper':
        return jsonify({'error': 'Only shopkeepers can add products'}), 403
    
    # Get the shopkeeper's shop
    shop = ShopModel.find_by_owner(user_id)
    
    if not shop:
        return jsonify({'error': 'You must create a shop first'}), 400
    
    # Validate required fields
    required_fields = ['name', 'original_price', 'bargain_min', 'bargain_max']
    for field in required_fields:
        if not request.form.get(field):
            return jsonify({'error': f'{field} is required'}), 400
    
    # Validate prices
    try:
        original_price = float(request.form['original_price'])
        bargain_min = float(request.form['bargain_min'])
        bargain_max = float(request.form['bargain_max'])
    except ValueError:
        return jsonify({'error': 'Prices must be valid numbers'}), 400
    
    if bargain_min > bargain_max:
        return jsonify({'error': 'bargain_min cannot be greater than bargain_max'}), 400
    
    if bargain_max > original_price:
        return jsonify({'error': 'bargain_max cannot be greater than original_price'}), 400
    
    # Handle image upload
    image_filename = None
    if 'image' in request.files:
        file = request.files['image']
        if file and file.filename and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            # Add timestamp to make filename unique
            import time
            filename = f"{int(time.time())}_{filename}"
            file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], filename))
            image_filename = filename
    
    # Create product
    product = ProductModel.create_product(
        shop_id=str(shop['_id']),
        name=request.form['name'],
        image=image_filename,
        original_price=original_price,
        bargain_min=bargain_min,
        bargain_max=bargain_max,
        max_attempts=int(request.form.get('max_attempts', 3)),
        discount_percent=float(request.form.get('discount_percent', 5))
    )
    
    return jsonify({
        'message': 'Product created successfully',
        'product': ProductModel.to_json(product)
    }), 201


@products_bp.route('/<product_id>', methods=['PUT'])
@jwt_required()
def update_product(product_id):
    """
    Update a product (owner only).
    """
    user_id = get_jwt_identity()
    
    product = ProductModel.find_by_id(product_id)
    
    if not product:
        return jsonify({'error': 'Product not found'}), 404
    
    # Verify ownership
    shop = ShopModel.find_by_id(product['shop_id'])
    if str(shop['owner_id']) != user_id:
        return jsonify({'error': 'You do not own this product'}), 403
    
    # Get update data
    update_data = {}
    
    # Handle form data
    allowed_fields = ['name', 'original_price', 'bargain_min', 'bargain_max', 
                      'max_attempts', 'discount_percent']
    
    for field in allowed_fields:
        if request.form.get(field):
            if field in ['original_price', 'bargain_min', 'bargain_max', 'discount_percent']:
                update_data[field] = float(request.form[field])
            elif field == 'max_attempts':
                update_data[field] = int(request.form[field])
            else:
                update_data[field] = request.form[field]
    
    # Handle image upload
    if 'image' in request.files:
        file = request.files['image']
        if file and file.filename and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            import time
            filename = f"{int(time.time())}_{filename}"
            file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], filename))
            update_data['image'] = filename
    
    if not update_data:
        return jsonify({'error': 'No valid fields to update'}), 400
    
    ProductModel.update_product(product_id, update_data)
    
    updated_product = ProductModel.find_by_id(product_id)
    return jsonify({
        'message': 'Product updated successfully',
        'product': ProductModel.to_json(updated_product)
    }), 200


@products_bp.route('/<product_id>', methods=['DELETE'])
@jwt_required()
def delete_product(product_id):
    """
    Delete a product (soft delete, owner only).
    """
    user_id = get_jwt_identity()
    
    product = ProductModel.find_by_id(product_id)
    
    if not product:
        return jsonify({'error': 'Product not found'}), 404
    
    # Verify ownership
    shop = ShopModel.find_by_id(product['shop_id'])
    if str(shop['owner_id']) != user_id:
        return jsonify({'error': 'You do not own this product'}), 403
    
    ProductModel.delete_product(product_id)
    
    return jsonify({
        'message': 'Product deleted successfully'
    }), 200


@products_bp.route('/image/<filename>', methods=['GET'])
def get_product_image(filename):
    """
    Serve a product image.
    """
    return send_from_directory(current_app.config['UPLOAD_FOLDER'], filename)
