"""
Data models for Asana seed data generation.
Provides Pydantic-like validation and serialization.
"""

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from datetime import datetime, date
import uuid


# =============================================================================
# Organizational Models
# =============================================================================


@dataclass
class Organization:
    organization_id: str
    name: str
    is_organization: bool = True
    email_domain: str = ""
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "organization_id": self.organization_id,
            "name": self.name,
            "is_organization": self.is_organization,
            "email_domain": self.email_domain,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }


@dataclass
class Team:
    team_id: str
    organization_id: str
    name: str
    description: str = ""
    team_type: str = "engineering"
    visibility: str = "public"
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "team_id": self.team_id,
            "organization_id": self.organization_id,
            "name": self.name,
            "description": self.description,
            "team_type": self.team_type,
            "visibility": self.visibility,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }


@dataclass
class User:
    user_id: str
    organization_id: str
    email: str
    first_name: str
    last_name: str
    job_title: str = ""
    department: str = "engineering"
    seniority_level: str = "mid"
    is_active: bool = True
    timezone: str = "America/Los_Angeles"
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    last_active_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "user_id": self.user_id,
            "organization_id": self.organization_id,
            "email": self.email,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "job_title": self.job_title,
            "department": self.department,
            "seniority_level": self.seniority_level,
            "is_active": self.is_active,
            "timezone": self.timezone,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "last_active_at": self.last_active_at.isoformat(),
        }

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"


@dataclass
class TeamMembership:
    membership_id: str
    team_id: str
    user_id: str
    role: str = "member"
    is_team_lead: bool = False
    joined_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "membership_id": self.membership_id,
            "team_id": self.team_id,
            "user_id": self.user_id,
            "role": self.role,
            "is_team_lead": self.is_team_lead,
            "joined_at": self.joined_at.isoformat(),
        }


# =============================================================================
# Project Models
# =============================================================================


@dataclass
class Project:
    project_id: str
    organization_id: str
    name: str
    team_id: Optional[str] = None
    description: str = ""
    color: str = "light-blue"
    icon: str = "tasks"
    project_type: str = "kanban"
    status: str = "active"
    privacy: str = "team"
    owner_id: Optional[str] = None
    start_date: Optional[date] = None
    due_date: Optional[date] = None
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    archived_at: Optional[datetime] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "project_id": self.project_id,
            "organization_id": self.organization_id,
            "team_id": self.team_id,
            "name": self.name,
            "description": self.description,
            "color": self.color,
            "icon": self.icon,
            "project_type": self.project_type,
            "status": self.status,
            "privacy": self.privacy,
            "owner_id": self.owner_id,
            "start_date": self.start_date.isoformat() if self.start_date else None,
            "due_date": self.due_date.isoformat() if self.due_date else None,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "archived_at": self.archived_at.isoformat() if self.archived_at else None,
        }


@dataclass
class Section:
    section_id: str
    project_id: str
    name: str
    position: int = 0
    created_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "section_id": self.section_id,
            "project_id": self.project_id,
            "name": self.name,
            "position": self.position,
            "created_at": self.created_at.isoformat(),
        }


@dataclass
class ProjectMember:
    project_member_id: str
    project_id: str
    user_id: str
    role: str = "editor"
    added_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "project_member_id": self.project_member_id,
            "project_id": self.project_id,
            "user_id": self.user_id,
            "role": self.role,
            "added_at": self.added_at.isoformat(),
        }


# =============================================================================
# Task Models
# =============================================================================


@dataclass
class Task:
    task_id: str
    name: str
    project_id: Optional[str] = None
    section_id: Optional[str] = None
    parent_task_id: Optional[str] = None
    description: str = ""
    assignee_id: Optional[str] = None
    created_by_id: str = ""
    task_type: str = "task"
    priority: str = "medium"
    due_date: Optional[date] = None
    due_time: Optional[str] = None
    start_date: Optional[date] = None
    completed: bool = False
    completed_at: Optional[datetime] = None
    completed_by_id: Optional[str] = None
    is_blocked: bool = False
    is_blocking: bool = False
    num_likes: int = 0
    num_subtasks: int = 0
    estimated_hours: Optional[float] = None
    actual_hours: Optional[float] = None
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "task_id": self.task_id,
            "project_id": self.project_id,
            "section_id": self.section_id,
            "parent_task_id": self.parent_task_id,
            "name": self.name,
            "description": self.description,
            "assignee_id": self.assignee_id,
            "created_by_id": self.created_by_id,
            "task_type": self.task_type,
            "priority": self.priority,
            "due_date": self.due_date.isoformat() if self.due_date else None,
            "due_time": self.due_time,
            "start_date": self.start_date.isoformat() if self.start_date else None,
            "completed": self.completed,
            "completed_at": self.completed_at.isoformat()
            if self.completed_at
            else None,
            "completed_by_id": self.completed_by_id,
            "is_blocked": self.is_blocked,
            "is_blocking": self.is_blocking,
            "num_likes": self.num_likes,
            "num_subtasks": self.num_subtasks,
            "estimated_hours": self.estimated_hours,
            "actual_hours": self.actual_hours,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }

    @property
    def is_subtask(self) -> bool:
        return self.parent_task_id is not None


@dataclass
class TaskDependency:
    dependency_id: str
    dependent_task_id: str
    blocking_task_id: str
    created_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "dependency_id": self.dependency_id,
            "dependent_task_id": self.dependent_task_id,
            "blocking_task_id": self.blocking_task_id,
            "created_at": self.created_at.isoformat(),
        }


@dataclass
class Comment:
    comment_id: str
    task_id: str
    author_id: str
    content: str
    comment_type: str = "comment"
    is_edited: bool = False
    is_pinned: bool = False
    num_likes: int = 0
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: Optional[datetime] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "comment_id": self.comment_id,
            "task_id": self.task_id,
            "author_id": self.author_id,
            "content": self.content,
            "comment_type": self.comment_type,
            "is_edited": self.is_edited,
            "is_pinned": self.is_pinned,
            "num_likes": self.num_likes,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


@dataclass
class TaskStory:
    story_id: str
    task_id: str
    actor_id: Optional[str] = None
    story_type: str = "created"
    old_value: Optional[str] = None
    new_value: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "story_id": self.story_id,
            "task_id": self.task_id,
            "actor_id": self.actor_id,
            "story_type": self.story_type,
            "old_value": self.old_value,
            "new_value": self.new_value,
            "created_at": self.created_at.isoformat(),
        }


# =============================================================================
# Custom Field Models
# =============================================================================


@dataclass
class CustomFieldDefinition:
    custom_field_id: str
    organization_id: str
    name: str
    field_type: str
    description: str = ""
    is_global: bool = True
    precision: int = 0
    currency_code: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "custom_field_id": self.custom_field_id,
            "organization_id": self.organization_id,
            "name": self.name,
            "description": self.description,
            "field_type": self.field_type,
            "is_global": self.is_global,
            "precision": self.precision,
            "currency_code": self.currency_code,
            "created_at": self.created_at.isoformat(),
        }


@dataclass
class CustomFieldEnumOption:
    option_id: str
    custom_field_id: str
    name: str
    color: str = "light-blue"
    position: int = 0
    is_enabled: bool = True

    def to_dict(self) -> Dict[str, Any]:
        return {
            "option_id": self.option_id,
            "custom_field_id": self.custom_field_id,
            "name": self.name,
            "color": self.color,
            "position": self.position,
            "is_enabled": self.is_enabled,
        }


@dataclass
class CustomFieldValue:
    value_id: str
    task_id: str
    custom_field_id: str
    text_value: Optional[str] = None
    number_value: Optional[float] = None
    enum_value_id: Optional[str] = None
    date_value: Optional[date] = None
    people_value: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "value_id": self.value_id,
            "task_id": self.task_id,
            "custom_field_id": self.custom_field_id,
            "text_value": self.text_value,
            "number_value": self.number_value,
            "enum_value_id": self.enum_value_id,
            "date_value": self.date_value.isoformat() if self.date_value else None,
            "people_value": self.people_value,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }


@dataclass
class ProjectCustomField:
    project_custom_field_id: str
    project_id: str
    custom_field_id: str
    is_required: bool = False
    position: int = 0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "project_custom_field_id": self.project_custom_field_id,
            "project_id": self.project_id,
            "custom_field_id": self.custom_field_id,
            "is_required": self.is_required,
            "position": self.position,
        }


# =============================================================================
# Tag Models
# =============================================================================


@dataclass
class Tag:
    tag_id: str
    organization_id: str
    name: str
    color: str = "light-blue"
    description: str = ""
    created_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "tag_id": self.tag_id,
            "organization_id": self.organization_id,
            "name": self.name,
            "color": self.color,
            "description": self.description,
            "created_at": self.created_at.isoformat(),
        }


@dataclass
class TaskTag:
    task_tag_id: str
    task_id: str
    tag_id: str
    tagged_at: datetime = field(default_factory=datetime.now)
    tagged_by_id: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "task_tag_id": self.task_tag_id,
            "task_id": self.task_id,
            "tag_id": self.tag_id,
            "tagged_at": self.tagged_at.isoformat(),
            "tagged_by_id": self.tagged_by_id,
        }
