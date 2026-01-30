"""
Helper utilities for TownCart.
"""

from bson import ObjectId
from datetime import datetime


def is_valid_object_id(id_string):
    """
    Check if a string is a valid MongoDB ObjectId.
    
    Args:
        id_string: String to validate
    
    Returns:
        bool: True if valid ObjectId
    """
    try:
        ObjectId(id_string)
        return True
    except:
        return False


def format_currency(amount, currency='INR'):
    """
    Format a number as currency.
    
    Args:
        amount: The amount to format
        currency: Currency code (default INR)
    
    Returns:
        str: Formatted currency string
    """
    if currency == 'INR':
        return f"₹{amount:,.2f}"
    elif currency == 'USD':
        return f"${amount:,.2f}"
    return f"{amount:,.2f}"


def time_ago(dt):
    """
    Get a human-readable time difference.
    
    Args:
        dt: datetime object
    
    Returns:
        str: Human-readable time difference
    """
    if not dt:
        return "Unknown"
    
    now = datetime.utcnow()
    diff = now - dt
    
    seconds = diff.total_seconds()
    
    if seconds < 60:
        return "Just now"
    elif seconds < 3600:
        minutes = int(seconds / 60)
        return f"{minutes} minute{'s' if minutes != 1 else ''} ago"
    elif seconds < 86400:
        hours = int(seconds / 3600)
        return f"{hours} hour{'s' if hours != 1 else ''} ago"
    elif seconds < 604800:
        days = int(seconds / 86400)
        return f"{days} day{'s' if days != 1 else ''} ago"
    else:
        return dt.strftime("%B %d, %Y")


def sanitize_filename(filename):
    """
    Sanitize a filename for safe storage.
    
    Args:
        filename: Original filename
    
    Returns:
        str: Sanitized filename
    """
    import re
    # Remove any path components
    filename = filename.split('/')[-1].split('\\')[-1]
    # Remove special characters
    filename = re.sub(r'[^\w\s.-]', '', filename)
    # Replace spaces with underscores
    filename = filename.replace(' ', '_')
    return filename


def paginate_results(query_results, page=1, per_page=10):
    """
    Paginate a list of results.
    
    Args:
        query_results: List of results
        page: Page number (1-indexed)
        per_page: Items per page
    
    Returns:
        dict: Paginated results with metadata
    """
    total = len(query_results)
    start = (page - 1) * per_page
    end = start + per_page
    
    return {
        'items': query_results[start:end],
        'page': page,
        'per_page': per_page,
        'total': total,
        'pages': (total + per_page - 1) // per_page,
        'has_next': end < total,
        'has_prev': page > 1
    }
