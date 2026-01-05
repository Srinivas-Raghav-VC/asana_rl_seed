"""
Configuration module for Asana seed data generation.
All tunable parameters centralized here.
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import List, Dict, Optional


@dataclass
class GenerationConfig:
    """Configuration for seed data generation."""

    # Organization scale
    num_employees: int = 7500  # Midpoint of 5000-10000 range

    # Entity counts
    num_teams: int = 80  # ~94 employees per team avg
    num_projects: int = 200  # ~40 employees per project
    num_tasks_per_project_avg: int = 50
    num_sections_per_project: int = 3  # To Do, In Progress, Done
    num_custom_fields: int = 15
    num_tags: int = 30
    num_attachments_per_task_prob: float = 0.15
    num_comments_per_task_avg: float = 2.5

    # Date range
    start_date: datetime = datetime(2025, 7, 1)  # 6 months ago
    end_date: datetime = datetime(2026, 1, 5)  # Today

    # Distributions based on research
    # Task completion rates by project type
    completion_rate_sprint: float = 0.78
    completion_rate_bug_tracking: float = 0.65
    completion_rate_ongoing: float = 0.45

    # Due date distribution
    due_date_within_week: float = 0.25
    due_date_within_month: float = 0.40
    due_date_within_quarter: float = 0.20
    due_date_overdue: float = 0.05
    due_date_none: float = 0.10

    # Task assignment
    unassigned_rate: float = 0.15

    # Sprint durations
    sprint_duration_days: int = 14  # 2 weeks

    # Weekends avoidance
    avoid_weekends_for_due_date: float = 0.85

    # Task creation patterns by day (Mon=0, Sun=6)
    task_creation_by_day: List[float] = field(default_factory=list)

    # Subtask probability
    subtask_probability: float = 0.35

    # Task type distribution
    task_type_distribution: Dict[str, float] = field(default_factory=dict)

    # Priority distribution
    priority_distribution: Dict[str, float] = field(default_factory=dict)

    # Department distribution for 7500 employee B2B SaaS company
    department_distribution: Dict[str, float] = field(default_factory=dict)

    # Seniority distribution
    seniority_distribution: Dict[str, float] = field(default_factory=dict)

    # Description content
    description_empty_rate: float = 0.20
    description_short_rate: float = 0.50  # 1-3 sentences
    description_detailed_rate: float = 0.30  # Bullet points

    # LLM settings
    llm_temperature: float = 0.8
    llm_max_tokens: int = 200

    def __post_init__(self):
        """Initialize derived distributions."""
        self.task_creation_by_day = [
            0.18,  # Monday (high)
            0.19,  # Tuesday (highest)
            0.18,  # Wednesday (high)
            0.16,  # Thursday (medium)
            0.12,  # Friday (lower)
            0.08,  # Saturday (low)
            0.09,  # Sunday (low)
        ]

        self.task_type_distribution = {
            "task": 0.75,
            "subtask": 0.18,
            "milestone": 0.05,
            "approval": 0.02,
        }

        self.priority_distribution = {
            "low": 0.25,
            "medium": 0.45,
            "high": 0.20,
            "urgent": 0.10,
        }

        # Based on B2B SaaS company structures (7500 employees)
        self.department_distribution = {
            "engineering": 0.35,  # 2625
            "sales": 0.15,  # 1125
            "marketing": 0.10,  # 750
            "product": 0.08,  # 600
            "customer_success": 0.12,  # 900
            "operations": 0.06,  # 450
            "hr": 0.04,  # 300
            "finance": 0.03,  # 225
            "legal": 0.02,  # 150
            "executive": 0.02,  # 150
            "design": 0.03,  # 225
        }

        # Tech company seniority distribution
        self.seniority_distribution = {
            "intern": 0.03,
            "junior": 0.20,
            "mid": 0.35,
            "senior": 0.25,
            "staff": 0.08,
            "principal": 0.04,
            "manager": 0.03,
            "director": 0.015,
            "vp": 0.005,
            "c_level": 0.005,
        }

    @property
    def time_span_days(self) -> int:
        """Total time span in days."""
        return (self.end_date - self.start_date).days


# Default configuration instance
DEFAULT_CONFIG = GenerationConfig()
