"""
Input validation utilities.
Contains intentional syntax errors.
"""

from typing import Optional


def validate_email(email: str) -> bool:
    """Validate email format."""
    if not email or "@" not in email:
        return False

    # Syntax Error: Missing closing parenthesis
    parts = email.split("@"
    return len(parts) == 2


def validate_age(age: int) -> bool:
    """Validate age is positive."""
    # Syntax Error: Missing colon
    if age > 0 and age < 150
        return True
    return False


def validate_username(username: str) -> bool:
    """Validate username format."""
    if not username:
        return False

    # Syntax Error: Missing closing bracket
    if len(username) < 3 or len(username > 20:
        return False

    return username.isalnum()


if __name__ == "__main__":
    print(f"Valid email: {validate_email('test@example.com')}")
    print(f"Valid age: {validate_age(25)}")
    print(f"Valid username: {validate_username('john_doe')}")
