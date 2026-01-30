"""
Bargain Service for TownCart.
Handles bargaining business logic.
"""

from app.models.bargain_attempt import BargainAttemptModel
from app.models.product import ProductModel
from app.models.price_lock import PriceLockModel


class BargainService:
    """
    Service class for bargaining operations.
    Centralizes bargaining business logic.
    """
    
    @staticmethod
    def can_user_bargain(user_id, product_id):
        """
        Check if a user can bargain on a product.
        
        Args:
            user_id: The user's ID
            product_id: The product's ID
        
        Returns:
            tuple: (can_bargain: bool, reason: str)
        """
        product = ProductModel.find_by_id(product_id)
        
        if not product:
            return False, "Product not found"
        
        if not product.get('is_active', True):
            return False, "Product is not available"
        
        # Check if product is locked by another user
        active_lock = PriceLockModel.find_active_lock(product_id)
        if active_lock and str(active_lock['user_id']) != str(user_id):
            return False, "Product is currently locked by another user"
        
        # Check user's bargain status
        attempt = BargainAttemptModel.find_by_user_product(user_id, product_id)
        
        if not attempt:
            return True, "User can start bargaining"
        
        if attempt['state'] != BargainAttemptModel.STATE_ACTIVE:
            return False, f"Bargaining state is {attempt['state']}"
        
        if attempt['attempts_remaining'] <= 0:
            return False, "No bargaining attempts remaining"
        
        return True, "User can bargain"
    
    @staticmethod
    def validate_bargain_price(product_id, offered_price):
        """
        Validate if an offered price is within the acceptable range.
        
        Args:
            product_id: The product's ID
            offered_price: The price offered by the user
        
        Returns:
            tuple: (is_valid: bool, message: str)
        """
        product = ProductModel.find_by_id(product_id)
        
        if not product:
            return False, "Product not found"
        
        offered_price = float(offered_price)
        
        if offered_price < 0:
            return False, "Price cannot be negative"
        
        if offered_price < product['bargain_min']:
            return False, "Price is below the minimum acceptable range"
        
        if offered_price > product['bargain_max']:
            return False, "Price is above the maximum acceptable range"
        
        return True, "Price is within acceptable range"
    
    @staticmethod
    def get_discount_price(product_id):
        """
        Calculate the discounted price for a product.
        
        Args:
            product_id: The product's ID
        
        Returns:
            float: The discounted price
        """
        product = ProductModel.find_by_id(product_id)
        
        if not product:
            return None
        
        discount_percent = product.get('discount_percent', 5)
        original_price = product['original_price']
        
        discount_amount = original_price * (discount_percent / 100)
        discounted_price = original_price - discount_amount
        
        return round(discounted_price, 2)
    
    @staticmethod
    def get_user_bargain_summary(user_id, product_id):
        """
        Get a summary of user's bargaining status for a product.
        
        Args:
            user_id: The user's ID
            product_id: The product's ID
        
        Returns:
            dict: Summary of bargaining status
        """
        product = ProductModel.find_by_id(product_id)
        
        if not product:
            return None
        
        attempt = BargainAttemptModel.find_by_user_product(user_id, product_id)
        active_lock = PriceLockModel.find_active_lock(product_id)
        user_lock = PriceLockModel.find_user_active_lock(user_id, product_id)
        
        summary = {
            'product_id': str(product_id),
            'original_price': product['original_price'],
            'bargain_range': {
                'min': product['bargain_min'],
                'max': product['bargain_max']
            },
            'max_attempts': product['max_attempts'],
            'discount_percent': product['discount_percent'],
            'discount_price': BargainService.get_discount_price(product_id),
            'has_started_bargaining': attempt is not None,
            'is_locked_by_other': active_lock is not None and str(active_lock['user_id']) != str(user_id),
            'has_own_lock': user_lock is not None
        }
        
        if attempt:
            summary['attempts_used'] = len(attempt.get('attempts_made', []))
            summary['attempts_remaining'] = attempt['attempts_remaining']
            summary['state'] = attempt['state']
            summary['successful_price'] = attempt.get('successful_price')
        else:
            summary['attempts_used'] = 0
            summary['attempts_remaining'] = product['max_attempts']
            summary['state'] = 'not_started'
            summary['successful_price'] = None
        
        if user_lock:
            summary['lock_info'] = PriceLockModel.to_json(user_lock)
        
        return summary
