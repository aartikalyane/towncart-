"""
User Model for TownCart.
Handles user data operations including registration and authentication.
"""

from datetime import datetime
from bson import ObjectId
import bcrypt
from app import mongo


class UserModel:
    """
    User model class for database operations.
    Supports both 'user' (customer) and 'shopkeeper' roles.
    """
    
    collection_name = 'users'
    
    @staticmethod
    def get_collection():
        """Get the users collection from MongoDB."""
        return mongo.db[UserModel.collection_name]
    
    @staticmethod
    def create_user(name, email, password, role='user'):
        """
        Create a new user in the database.
        
        Args:
            name: User's full name
            email: User's email (must be unique)
            password: Plain text password (will be hashed)
            role: Either 'user' or 'shopkeeper'
        
        Returns:
            dict: Created user document or None if email exists
        """
        collection = UserModel.get_collection()
        
        # Check if email already exists
        if collection.find_one({'email': email.lower()}):
            return None
        
        # Hash the password
        password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        
        user_doc = {
            'name': name,
            'email': email.lower(),
            'password_hash': password_hash,
            'role': role,
            'followed_shops': [],  # List of shop IDs the user follows
            'has_shop': False,  # For shopkeepers - indicates if they've created a shop
            'created_at': datetime.utcnow()
        }
        
        result = collection.insert_one(user_doc)
        user_doc['_id'] = result.inserted_id
        
        return user_doc
    
    @staticmethod
    def find_by_email(email):
        """Find a user by their email address."""
        return UserModel.get_collection().find_one({'email': email.lower()})
    
    @staticmethod
    def find_by_id(user_id):
        """Find a user by their ID."""
        if isinstance(user_id, str):
            user_id = ObjectId(user_id)
        return UserModel.get_collection().find_one({'_id': user_id})
    
    @staticmethod
    def verify_password(stored_hash, password):
        """
        Verify a password against the stored hash.
        
        Args:
            stored_hash: The bcrypt hash stored in database
            password: Plain text password to verify
        
        Returns:
            bool: True if password matches, False otherwise
        """
        return bcrypt.checkpw(password.encode('utf-8'), stored_hash)
    
    @staticmethod
    def update_user(user_id, update_data):
        """
        Update user data.
        
        Args:
            user_id: User's ObjectId
            update_data: Dictionary of fields to update
        
        Returns:
            bool: True if update was successful
        """
        if isinstance(user_id, str):
            user_id = ObjectId(user_id)
        
        result = UserModel.get_collection().update_one(
            {'_id': user_id},
            {'$set': update_data}
        )
        return result.modified_count > 0
    
    @staticmethod
    def add_followed_shop(user_id, shop_id):
        """Add a shop to user's followed shops list."""
        if isinstance(user_id, str):
            user_id = ObjectId(user_id)
        if isinstance(shop_id, str):
            shop_id = ObjectId(shop_id)
        
        return UserModel.get_collection().update_one(
            {'_id': user_id},
            {'$addToSet': {'followed_shops': shop_id}}
        )
    
    @staticmethod
    def remove_followed_shop(user_id, shop_id):
        """Remove a shop from user's followed shops list."""
        if isinstance(user_id, str):
            user_id = ObjectId(user_id)
        if isinstance(shop_id, str):
            shop_id = ObjectId(shop_id)
        
        return UserModel.get_collection().update_one(
            {'_id': user_id},
            {'$pull': {'followed_shops': shop_id}}
        )
    
    @staticmethod
    def to_json(user):
        """
        Convert user document to JSON-serializable format.
        Excludes sensitive information like password hash.
        """
        if not user:
            return None
        
        return {
            'id': str(user['_id']),
            'name': user['name'],
            'email': user['email'],
            'role': user['role'],
            'followed_shops': [str(sid) for sid in user.get('followed_shops', [])],
            'has_shop': user.get('has_shop', False),
            'created_at': user['created_at'].isoformat() if user.get('created_at') else None
        }
