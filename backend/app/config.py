"""
Configuration settings for TownCart application.
"""

import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Base configuration class."""
    
    # MongoDB
    MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017/towncart')
    
    # JWT
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'dev-secret-key')
    JWT_ACCESS_TOKEN_EXPIRES = 86400  # 24 hours in seconds
    
    # File Upload
    UPLOAD_FOLDER = os.getenv('UPLOAD_FOLDER', 'uploads')
    MAX_CONTENT_LENGTH = int(os.getenv('MAX_CONTENT_LENGTH', 16777216))  # 16MB
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
    
    # Business Domains
    DOMAINS = [
        'Grocery',
        'Clothing',
        'Electronics',
        'Furniture',
        'Pharmacy',
        'Bakery',
        'Hardware',
        'Stationery',
        'Sports',
        'Books'
    ]
    
    # Price Lock Configuration
    PRICE_LOCK_DURATION_MINUTES = 30  # How long a price lock lasts
    
    # Default discount percentage if not set by shopkeeper
    DEFAULT_DISCOUNT_PERCENT = 5


class DevelopmentConfig(Config):
    """Development configuration."""
    DEBUG = True


class ProductionConfig(Config):
    """Production configuration."""
    DEBUG = False


# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
