"""
Utility functions for Asana seed data generation.
"""

import random
import uuid
import string
from datetime import datetime, timedelta, date
from typing import List, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def generate_uuid() -> str:
    """Generate UUIDv4 string (matches Asana GID format)."""
    return str(uuid.uuid4())


def weighted_choice(items: List, weights: List[float]):
    """Choose an item from a list based on weights."""
    return random.choices(items, weights=weights, k=1)[0]


def random_date(start: datetime, end: datetime) -> datetime:
    """Generate a random datetime between start and end."""
    delta = end - start
    random_seconds = random.randint(0, int(delta.total_seconds()))
    return start + timedelta(seconds=random_seconds)


def random_date_in_range(
    start_date: date, days: int, avoid_weekends: bool = False
) -> date:
    """Generate a random date within a range of days from start_date."""
    max_attempts = 100
    offset = 0
    for _ in range(max_attempts):
        offset = random.randint(0, days)
        result = start_date + timedelta(days=offset)
        if not avoid_weekends:
            return result
        if result.weekday() < 5:  # Monday=0, Friday=4
            return result
    return start_date + timedelta(days=offset)


def avoid_weekend(date_obj: date) -> date:
    """If date is weekend, move to nearest weekday."""
    if date_obj.weekday() == 5:  # Saturday
        return date_obj + timedelta(days=2)
    elif date_obj.weekday() == 6:  # Sunday
        return date_obj + timedelta(days=1)
    return date_obj


def is_weekend(date_obj: date) -> bool:
    """Check if date is weekend."""
    return date_obj.weekday() >= 5


def random_int(min_val: int, max_val: int) -> int:
    """Generate random integer in range [min_val, max_val]."""
    return random.randint(min_val, max_val)


def random_float(min_val: float, max_val: float) -> float:
    """Generate random float in range [min_val, max_val]."""
    return random.uniform(min_val, max_val)


def random_bool(probability: float = 0.5) -> bool:
    """Generate random boolean with given probability."""
    return random.random() < probability


def choose_from_distribution(dist: dict) -> str:
    """Choose a key from a distribution dict where values are probabilities."""
    items = list(dist.keys())
    weights = list(dist.values())
    return weighted_choice(items, weights)


def log_normal_distribution(mean: float, std_dev: float) -> float:
    """
    Generate log-normally distributed value.
    Useful for cycle time distributions (completion times).
    """
    import math

    # Use Box-Muller transform for log-normal without numpy
    u1 = random.random()
    u2 = random.random()
    z = math.sqrt(-2.0 * math.log(u1)) * math.cos(2.0 * math.pi * u2)
    return math.exp(mean + std_dev * z)


def cycle_time_hours() -> float:
    """
    Generate realistic task cycle time in hours.
    Based on research: most tasks complete in 1-14 days.
    Uses log-normal distribution peaked around 2-3 days.
    """
    # Log-normal with mean=3.0 (72 hours), sigma=0.6
    hours = log_normal_distribution(3.0, 0.6)
    # Clip to reasonable range: 1 hour to 30 days
    return max(1.0, min(720.0, hours))


def generate_email(first_name: str, last_name: str, domain: str) -> str:
    """Generate realistic email address."""
    patterns = [
        f"{first_name.lower()}.{last_name.lower()}@{domain}",
        f"{first_name.lower()[0]}{last_name.lower()}@{domain}",
        f"{first_name.lower()}@{domain}",
        f"{first_name.lower()}_{last_name.lower()}@{domain}",
        f"{last_name.lower()}.{first_name.lower()[0]}@{domain}",
    ]
    return random.choice(patterns)


def sample_without_replacement(population: list, k: int) -> list:
    """Sample k items without replacement."""
    if len(population) <= k:
        return population.copy()
    return random.sample(population, k)


def clamp(n: int, min_val: int, max_val: int) -> int:
    """Clamp integer to range."""
    return max(min_val, min(max_val, n))


def generate_project_color() -> str:
    """Random Asana color code."""
    asana_colors = [
        "light-blue",
        "dark-blue",
        "light-green",
        "dark-green",
        "light-teal",
        "dark-teal",
        "light-yellow",
        "dark-yellow",
        "light-orange",
        "dark-orange",
        "light-red",
        "dark-red",
        "light-pink",
        "dark-pink",
        "light-purple",
        "dark-purple",
        "light-warm-gray",
        "dark-warm-gray",
        "light-cool-gray",
        "dark-cool-gray",
    ]
    return random.choice(asana_colors)


def generate_project_icon() -> str:
    """Random project icon."""
    icons = [
        "tasks",
        "flag",
        "star",
        "calendar",
        "tag",
        "paperclip",
        "pushpin",
        "magnifying-glass",
        "plus",
        "check",
    ]
    return random.choice(icons)


def get_day_of_week_weight(day_index: int, weights: List[float]) -> float:
    """Get weight for a specific day of week (0=Monday, 6=Sunday)."""
    return weights[day_index % 7]


def format_timestamp(dt: datetime) -> str:
    """Format datetime as ISO string."""
    return dt.isoformat()


class Timer:
    """Simple timer for performance tracking as context manager."""

    def __init__(self, name: str):
        self.name = name
        self.start_time = None
        self.end_time = None

    def __enter__(self):
        self.start_time = datetime.now()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.end_time = datetime.now()
        elapsed = self.end_time - self.start_time
        logger.info(f"{self.name} completed in {elapsed.total_seconds():.2f}s")
        return False

    def stop(self):
        """Stop the timer and log elapsed time."""
        if self.start_time and self.end_time is None:
            self.end_time = datetime.now()
        if self.start_time and self.end_time:
            elapsed = self.end_time - self.start_time
            logger.info(f"{self.name} completed in {elapsed.total_seconds():.2f}s")
            return elapsed
        return None


def validate_date_order(earlier: datetime, later: datetime, context: str = ""):
    """Validate that earlier comes before later."""
    if earlier > later:
        raise ValueError(
            f"Date order violation: {context}. Earlier: {earlier}, Later: {later}"
        )


def validate_not_none(value, name: str):
    """Validate that value is not None."""
    if value is None:
        raise ValueError(f"{name} cannot be None")
