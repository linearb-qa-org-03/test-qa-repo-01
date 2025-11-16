"""
Utility functions for common operations.
"""

from typing import List, Dict, Any


def process_data(data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Process a list of data dictionaries.

    Args:
        data: List of dictionaries to process

    Returns:
        Processed data
    """
    result = []
    for item in data:
        if item.get("active"):
            result.append(item)
    return result


def calculate_total(items: List[Dict[str, float]]) -> float:
    """
    Calculate total from items with 'price' key.

    Args:
        items: List of items with price

    Returns:
        Total sum
    """
    total = 0
    for item in items:
        total += item.get("price", 0)
    return total


def format_name(first: str, last: str) -> str:
    """
    Format full name.

    Args:
        first: First name
        last: Last name

    Returns:
        Formatted full name
    """
    return f"{first} {last}"
