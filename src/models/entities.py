"""
Data models representing Asana entities.
These dataclasses define the structure for all database entities.
"""

from dataclasses import dataclass, field
from datetime import datetime, date
from typing import Optional, List
from enum import Enum


class TaskType(Enum):
    TASK = "task"
    SUBTASK = "subtask"
    MILESTONE = "milestone"
    APPROVAL = "approval"


class Priority(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class ProjectStatus(Enum):
    ACTIVE = "active"
    ON_HOLD = "on_hold"
    ARCHIVED = "archived"
    COMPLETED = "completed"


class ProjectType(Enum):
    SPRINT = "sprint"
    KANBAN = "kanban"
    TIMELINE = "timeline"
    CALENDAR = "calendar"
    LIST = "list"
    BOARD = "board"


class SeniorityLevel(Enum):
    INTERN = "intern"
    JUNIOR = "junior"
    MID = "mid"
    SENIOR = "senior"
    STAFF = "staff"
    PRINCIPAL = "principal"
    MANAGER = "manager"
    DIRECTOR = "director"
    VP = "vp"
    C_LEVEL = "c_level"


class CustomFieldType(Enum):
    TEXT = "text"
    NUMBER = "number"
    ENUM = "enum"
    MULTI_ENUM = "multi_enum"
    DATE = "date"
    PEOPLE = "people"
    CURRENCY = "currency"


@dataclass
class Organization:
    organization_id: str
    name: str
    is_organization: bool = True
    email_domain: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)


@dataclass
class Team:
    team_id: str
    organization_id: str
    name: str
    description: Optional[str] = None
    team_type: str = "engineering"
    visibility: str = "public"
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)


@dataclass
class User:
    user_id: str
    organization_id: str
    email: str
    first_name: str
    last_name: str
    job_title: Optional[str] = None
    department: Optional[str] = None
    seniority_level: Optional[str] = None
    profile_photo_url: Optional[str] = None
    is_active: bool = True
    timezone: str = "America/Los_Angeles"
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    last_active_at: Optional[datetime] = None


@dataclass
class TeamMembership:
    membership_id: str
    team_id: str
    user_id: str
    role: str = "member"
    is_team_lead: bool = False
    joined_at: datetime = field(default_factory=datetime.now)


@dataclass
class Project:
    project_id: str
    organization_id: str
    name: str
    team_id: Optional[str] = None
    description: Optional[str] = None
    color: Optional[str] = None
    icon: Optional[str] = None
    project_type: str = "kanban"
    status: str = "active"
    privacy: str = "team"
    owner_id: Optional[str] = None
    start_date: Optional[date] = None
    due_date: Optional[date] = None
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    archived_at: Optional[datetime] = None


@dataclass
class Section:
    section_id: str
    project_id: str
    name: str
    position: int = 0
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class Task:
    task_id: str
    name: str
    created_by_id: str
    project_id: Optional[str] = None
    section_id: Optional[str] = None
    parent_task_id: Optional[str] = None
    description: Optional[str] = None
    assignee_id: Optional[str] = None
    task_type: str = "task"
    priority: Optional[str] = None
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


@dataclass
class TaskStory:
    story_id: str
    task_id: str
    story_type: str
    actor_id: Optional[str] = None
    old_value: Optional[str] = None
    new_value: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class Tag:
    tag_id: str
    organization_id: str
    name: str
    color: Optional[str] = None
    description: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class TaskTag:
    task_tag_id: str
    task_id: str
    tag_id: str
    tagged_at: datetime = field(default_factory=datetime.now)
    tagged_by_id: Optional[str] = None


@dataclass
class CustomFieldDefinition:
    custom_field_id: str
    organization_id: str
    name: str
    field_type: str
    description: Optional[str] = None
    is_global: bool = False
    precision: Optional[int] = None
    currency_code: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class CustomFieldEnumOption:
    option_id: str
    custom_field_id: str
    name: str
    color: Optional[str] = None
    position: int = 0
    is_enabled: bool = True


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


@dataclass
class Attachment:
    attachment_id: str
    task_id: str
    uploaded_by_id: str
    name: str
    file_type: Optional[str] = None
    file_size: Optional[int] = None
    url: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class TaskDependency:
    dependency_id: str
    dependent_task_id: str
    blocking_task_id: str
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class TaskFollower:
    follower_id: str
    task_id: str
    user_id: str
    followed_at: datetime = field(default_factory=datetime.now)


@dataclass
class ProjectMember:
    project_member_id: str
    project_id: str
    user_id: str
    role: str = "editor"
    added_at: datetime = field(default_factory=datetime.now)


@dataclass
class ProjectCustomField:
    project_custom_field_id: str
    project_id: str
    custom_field_id: str
    is_required: bool = False
    position: int = 0
