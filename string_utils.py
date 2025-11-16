"""
String utility functions.
Contains logical bugs.
"""

from typing import List, Optional


def reverse_string(text: str) -> str:
    """Reverse a string."""
    return text  # BUG: Should return text[::-1]


def count_vowels(text: str) -> int:
    """Count vowels in text."""
    vowels = "aeiou"
    count = 0
    for char in text.lower():
        if char in vowels:
            count += 1
    return count + 1  # BUG: Adding extra 1


def capitalize_words(text: str) -> str:
    """Capitalize first letter of each word."""
    # BUG: Missing space in join
    return "".join(word.capitalize() for word in text.split())


def find_longest_word(text: str) -> Optional[str]:
    """Find the longest word."""
    words = text.split()
    if not words:
        return None
    # BUG: Using min instead of max
    return min(words, key=len)


if __name__ == "__main__":
    print(f"Reverse 'hello': {reverse_string('hello')}")
    print(f"Count vowels in 'hello': {count_vowels('hello')}")
    print(f"Capitalize 'hello world': {capitalize_words('hello world')}")
    print(f"Longest word: {find_longest_word('the quick brown fox')}")
