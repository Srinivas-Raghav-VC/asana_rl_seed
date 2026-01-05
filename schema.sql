-- Asana Simulation Database Schema
-- Designed for B2B SaaS company with 5000-10000 employees
-- SQLite DDL

-- Enable foreign keys
PRAGMA foreign_keys = ON;

-- ============================================================================
-- CORE ORGANIZATIONAL ENTITIES
-- ============================================================================

-- Organizations/Workspaces: Top-level container
CREATE TABLE organizations (
    organization_id TEXT PRIMARY KEY,           -- UUID (Asana GID format)
    name TEXT NOT NULL,                         -- Company name
    is_organization BOOLEAN DEFAULT TRUE,       -- True for company domains
    email_domain TEXT,                          -- e.g., "acme.com"
    created_at TIMESTAMP NOT NULL,
    updated_at TIMESTAMP NOT NULL
);

-- Teams: Groups of users who collaborate on projects
CREATE TABLE teams (
    team_id TEXT PRIMARY KEY,                   -- UUID
    organization_id TEXT NOT NULL,
    name TEXT NOT NULL,                         -- e.g., "Platform Engineering"
    description TEXT,
    team_type TEXT CHECK(team_type IN ('engineering', 'product', 'design', 'marketing', 'sales', 'operations', 'hr', 'finance', 'legal', 'it', 'customer_success', 'executive')),
    visibility TEXT DEFAULT 'public' CHECK(visibility IN ('public', 'private', 'secret')),
    created_at TIMESTAMP NOT NULL,
    updated_at TIMESTAMP NOT NULL,
    FOREIGN KEY (organization_id) REFERENCES organizations(organization_id)
);

-- Users: Members of the workspace
CREATE TABLE users (
    user_id TEXT PRIMARY KEY,                   -- UUID
    organization_id TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    job_title TEXT,
    department TEXT,
    seniority_level TEXT CHECK(seniority_level IN ('intern', 'junior', 'mid', 'senior', 'staff', 'principal', 'manager', 'director', 'vp', 'c_level')),
    profile_photo_url TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    timezone TEXT DEFAULT 'America/Los_Angeles',
    created_at TIMESTAMP NOT NULL,              -- Account creation
    updated_at TIMESTAMP NOT NULL,
    last_active_at TIMESTAMP,
    FOREIGN KEY (organization_id) REFERENCES organizations(organization_id)
);

-- Team Memberships: Many-to-many relationship between users and teams
CREATE TABLE team_memberships (
    membership_id TEXT PRIMARY KEY,             -- UUID
    team_id TEXT NOT NULL,
    user_id TEXT NOT NULL,
    role TEXT DEFAULT 'member' CHECK(role IN ('member', 'admin', 'limited_access')),
    is_team_lead BOOLEAN DEFAULT FALSE,
    joined_at TIMESTAMP NOT NULL,
    FOREIGN KEY (team_id) REFERENCES teams(team_id),
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    UNIQUE(team_id, user_id)
);

-- ============================================================================
-- PROJECT MANAGEMENT ENTITIES
-- ============================================================================

-- Projects: Collections of tasks organized around a goal
CREATE TABLE projects (
    project_id TEXT PRIMARY KEY,                -- UUID
    organization_id TEXT NOT NULL,
    team_id TEXT,                               -- Primary team (nullable for cross-functional)
    name TEXT NOT NULL,
    description TEXT,
    color TEXT,                                 -- Asana color coding
    icon TEXT,                                  -- Asana icon
    project_type TEXT CHECK(project_type IN ('sprint', 'kanban', 'timeline', 'calendar', 'list', 'board')),
    status TEXT DEFAULT 'active' CHECK(status IN ('active', 'on_hold', 'archived', 'completed')),
    privacy TEXT DEFAULT 'team' CHECK(privacy IN ('public', 'team', 'private')),
    owner_id TEXT,                              -- Project owner
    start_date DATE,
    due_date DATE,
    created_at TIMESTAMP NOT NULL,
    updated_at TIMESTAMP NOT NULL,
    archived_at TIMESTAMP,
    FOREIGN KEY (organization_id) REFERENCES organizations(organization_id),
    FOREIGN KEY (team_id) REFERENCES teams(team_id),
    FOREIGN KEY (owner_id) REFERENCES users(user_id)
);

-- Project Members: Users with access to specific projects
CREATE TABLE project_members (
    project_member_id TEXT PRIMARY KEY,
    project_id TEXT NOT NULL,
    user_id TEXT NOT NULL,
    role TEXT DEFAULT 'editor' CHECK(role IN ('viewer', 'commenter', 'editor', 'admin')),
    added_at TIMESTAMP NOT NULL,
    FOREIGN KEY (project_id) REFERENCES projects(project_id),
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    UNIQUE(project_id, user_id)
);

-- Sections: Subdivisions within a project (columns in board view)
CREATE TABLE sections (
    section_id TEXT PRIMARY KEY,                -- UUID
    project_id TEXT NOT NULL,
    name TEXT NOT NULL,                         -- e.g., "To Do", "In Progress", "Done"
    position INTEGER NOT NULL,                  -- Order within project
    created_at TIMESTAMP NOT NULL,
    FOREIGN KEY (project_id) REFERENCES projects(project_id)
);

-- ============================================================================
-- TASK ENTITIES (Core work units)
-- ============================================================================

-- Tasks: The fundamental unit of work
CREATE TABLE tasks (
    task_id TEXT PRIMARY KEY,                   -- UUID
    project_id TEXT,                            -- Can be null (inbox tasks)
    section_id TEXT,
    parent_task_id TEXT,                        -- For subtasks (self-reference)
    name TEXT NOT NULL,
    description TEXT,                           -- Rich text / HTML
    assignee_id TEXT,                           -- Can be null (unassigned)
    created_by_id TEXT NOT NULL,
    task_type TEXT DEFAULT 'task' CHECK(task_type IN ('task', 'subtask', 'milestone', 'approval')),
    priority TEXT CHECK(priority IN ('low', 'medium', 'high', 'urgent')),
    due_date DATE,
    due_time TIME,                              -- Optional specific time
    start_date DATE,
    completed BOOLEAN DEFAULT FALSE,
    completed_at TIMESTAMP,
    completed_by_id TEXT,
    is_blocked BOOLEAN DEFAULT FALSE,
    is_blocking BOOLEAN DEFAULT FALSE,
    num_likes INTEGER DEFAULT 0,
    num_subtasks INTEGER DEFAULT 0,
    estimated_hours REAL,
    actual_hours REAL,
    created_at TIMESTAMP NOT NULL,
    updated_at TIMESTAMP NOT NULL,
    FOREIGN KEY (project_id) REFERENCES projects(project_id),
    FOREIGN KEY (section_id) REFERENCES sections(section_id),
    FOREIGN KEY (parent_task_id) REFERENCES tasks(task_id),
    FOREIGN KEY (assignee_id) REFERENCES users(user_id),
    FOREIGN KEY (created_by_id) REFERENCES users(user_id),
    FOREIGN KEY (completed_by_id) REFERENCES users(user_id)
);

-- Task Followers: Users who get notifications about a task
CREATE TABLE task_followers (
    follower_id TEXT PRIMARY KEY,
    task_id TEXT NOT NULL,
    user_id TEXT NOT NULL,
    followed_at TIMESTAMP NOT NULL,
    FOREIGN KEY (task_id) REFERENCES tasks(task_id),
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    UNIQUE(task_id, user_id)
);

-- Task Dependencies: Blocking relationships between tasks
CREATE TABLE task_dependencies (
    dependency_id TEXT PRIMARY KEY,
    dependent_task_id TEXT NOT NULL,            -- The task that's blocked
    blocking_task_id TEXT NOT NULL,             -- The task that blocks
    created_at TIMESTAMP NOT NULL,
    FOREIGN KEY (dependent_task_id) REFERENCES tasks(task_id),
    FOREIGN KEY (blocking_task_id) REFERENCES tasks(task_id),
    UNIQUE(dependent_task_id, blocking_task_id)
);

-- ============================================================================
-- COLLABORATION ENTITIES
-- ============================================================================

-- Comments/Stories: Activity and discussion on tasks
CREATE TABLE comments (
    comment_id TEXT PRIMARY KEY,                -- UUID
    task_id TEXT NOT NULL,
    author_id TEXT NOT NULL,
    content TEXT NOT NULL,                      -- Comment text (can include @mentions)
    comment_type TEXT DEFAULT 'comment' CHECK(comment_type IN ('comment', 'system', 'status_update')),
    is_edited BOOLEAN DEFAULT FALSE,
    is_pinned BOOLEAN DEFAULT FALSE,
    num_likes INTEGER DEFAULT 0,
    created_at TIMESTAMP NOT NULL,
    updated_at TIMESTAMP,
    FOREIGN KEY (task_id) REFERENCES tasks(task_id),
    FOREIGN KEY (author_id) REFERENCES users(user_id)
);

-- Task Stories: System-generated activity log
CREATE TABLE task_stories (
    story_id TEXT PRIMARY KEY,
    task_id TEXT NOT NULL,
    actor_id TEXT,                              -- User who performed action (null for system)
    story_type TEXT NOT NULL,                   -- 'assigned', 'due_date_changed', 'section_moved', etc.
    old_value TEXT,
    new_value TEXT,
    created_at TIMESTAMP NOT NULL,
    FOREIGN KEY (task_id) REFERENCES tasks(task_id),
    FOREIGN KEY (actor_id) REFERENCES users(user_id)
);

-- Attachments: Files attached to tasks
CREATE TABLE attachments (
    attachment_id TEXT PRIMARY KEY,             -- UUID
    task_id TEXT NOT NULL,
    uploaded_by_id TEXT NOT NULL,
    name TEXT NOT NULL,                         -- Original filename
    file_type TEXT,                             -- MIME type
    file_size INTEGER,                          -- Bytes
    url TEXT,                                   -- Storage URL
    created_at TIMESTAMP NOT NULL,
    FOREIGN KEY (task_id) REFERENCES tasks(task_id),
    FOREIGN KEY (uploaded_by_id) REFERENCES users(user_id)
);

-- ============================================================================
-- CUSTOM FIELDS (Flexible metadata system)
-- ============================================================================

-- Custom Field Definitions: User-defined fields at org/project level
CREATE TABLE custom_field_definitions (
    custom_field_id TEXT PRIMARY KEY,           -- UUID
    organization_id TEXT NOT NULL,
    name TEXT NOT NULL,                         -- e.g., "Priority", "Sprint", "Story Points"
    description TEXT,
    field_type TEXT NOT NULL CHECK(field_type IN ('text', 'number', 'enum', 'multi_enum', 'date', 'people', 'currency')),
    is_global BOOLEAN DEFAULT FALSE,            -- Available to all projects
    precision INTEGER,                          -- For number fields
    currency_code TEXT,                         -- For currency fields (e.g., 'USD')
    created_at TIMESTAMP NOT NULL,
    FOREIGN KEY (organization_id) REFERENCES organizations(organization_id)
);

-- Custom Field Enum Options: Choices for enum/multi_enum fields
CREATE TABLE custom_field_enum_options (
    option_id TEXT PRIMARY KEY,
    custom_field_id TEXT NOT NULL,
    name TEXT NOT NULL,
    color TEXT,
    position INTEGER NOT NULL,
    is_enabled BOOLEAN DEFAULT TRUE,
    FOREIGN KEY (custom_field_id) REFERENCES custom_field_definitions(custom_field_id)
);

-- Custom Field Values: Actual values assigned to tasks
CREATE TABLE custom_field_values (
    value_id TEXT PRIMARY KEY,
    task_id TEXT NOT NULL,
    custom_field_id TEXT NOT NULL,
    text_value TEXT,                            -- For text fields
    number_value REAL,                          -- For number/currency fields
    enum_value_id TEXT,                         -- FK to enum_options for enum fields
    date_value DATE,                            -- For date fields
    people_value TEXT,                          -- JSON array of user_ids for people fields
    created_at TIMESTAMP NOT NULL,
    updated_at TIMESTAMP NOT NULL,
    FOREIGN KEY (task_id) REFERENCES tasks(task_id),
    FOREIGN KEY (custom_field_id) REFERENCES custom_field_definitions(custom_field_id),
    FOREIGN KEY (enum_value_id) REFERENCES custom_field_enum_options(option_id),
    UNIQUE(task_id, custom_field_id)
);

-- Project Custom Fields: Which custom fields are enabled for each project
CREATE TABLE project_custom_fields (
    project_custom_field_id TEXT PRIMARY KEY,
    project_id TEXT NOT NULL,
    custom_field_id TEXT NOT NULL,
    is_required BOOLEAN DEFAULT FALSE,
    position INTEGER NOT NULL,
    FOREIGN KEY (project_id) REFERENCES projects(project_id),
    FOREIGN KEY (custom_field_id) REFERENCES custom_field_definitions(custom_field_id),
    UNIQUE(project_id, custom_field_id)
);

-- ============================================================================
-- TAGS (Labels across projects)
-- ============================================================================

-- Tags: Labels that can be applied across projects
CREATE TABLE tags (
    tag_id TEXT PRIMARY KEY,                    -- UUID
    organization_id TEXT NOT NULL,
    name TEXT NOT NULL,
    color TEXT,
    description TEXT,
    created_at TIMESTAMP NOT NULL,
    FOREIGN KEY (organization_id) REFERENCES organizations(organization_id)
);

-- Task Tags: Many-to-many relationship
CREATE TABLE task_tags (
    task_tag_id TEXT PRIMARY KEY,
    task_id TEXT NOT NULL,
    tag_id TEXT NOT NULL,
    tagged_at TIMESTAMP NOT NULL,
    tagged_by_id TEXT,
    FOREIGN KEY (task_id) REFERENCES tasks(task_id),
    FOREIGN KEY (tag_id) REFERENCES tags(tag_id),
    FOREIGN KEY (tagged_by_id) REFERENCES users(user_id),
    UNIQUE(task_id, tag_id)
);

-- ============================================================================
-- INDEXES FOR PERFORMANCE
-- ============================================================================

-- Organization lookups
CREATE INDEX idx_teams_org ON teams(organization_id);
CREATE INDEX idx_users_org ON users(organization_id);
CREATE INDEX idx_projects_org ON projects(organization_id);

-- Team lookups
CREATE INDEX idx_team_memberships_team ON team_memberships(team_id);
CREATE INDEX idx_team_memberships_user ON team_memberships(user_id);
CREATE INDEX idx_projects_team ON projects(team_id);

-- Task lookups (critical for performance)
CREATE INDEX idx_tasks_project ON tasks(project_id);
CREATE INDEX idx_tasks_section ON tasks(section_id);
CREATE INDEX idx_tasks_assignee ON tasks(assignee_id);
CREATE INDEX idx_tasks_parent ON tasks(parent_task_id);
CREATE INDEX idx_tasks_completed ON tasks(completed);
CREATE INDEX idx_tasks_due_date ON tasks(due_date);
CREATE INDEX idx_tasks_created_at ON tasks(created_at);

-- Comments and activity
CREATE INDEX idx_comments_task ON comments(task_id);
CREATE INDEX idx_comments_author ON comments(author_id);
CREATE INDEX idx_task_stories_task ON task_stories(task_id);

-- Custom fields
CREATE INDEX idx_custom_field_values_task ON custom_field_values(task_id);
CREATE INDEX idx_custom_field_values_field ON custom_field_values(custom_field_id);

-- Tags
CREATE INDEX idx_task_tags_task ON task_tags(task_id);
CREATE INDEX idx_task_tags_tag ON task_tags(tag_id);

-- ============================================================================
-- VIEWS FOR COMMON QUERIES
-- ============================================================================

-- Active tasks with full context
CREATE VIEW v_tasks_full AS
SELECT 
    t.*,
    p.name as project_name,
    p.project_type,
    s.name as section_name,
    u_assignee.first_name || ' ' || u_assignee.last_name as assignee_name,
    u_creator.first_name || ' ' || u_creator.last_name as creator_name,
    tm.name as team_name
FROM tasks t
LEFT JOIN projects p ON t.project_id = p.project_id
LEFT JOIN sections s ON t.section_id = s.section_id
LEFT JOIN users u_assignee ON t.assignee_id = u_assignee.user_id
LEFT JOIN users u_creator ON t.created_by_id = u_creator.user_id
LEFT JOIN teams tm ON p.team_id = tm.team_id;

-- Team workload summary
CREATE VIEW v_team_workload AS
SELECT 
    tm.team_id,
    tm.name as team_name,
    COUNT(DISTINCT u.user_id) as member_count,
    COUNT(DISTINCT t.task_id) as total_tasks,
    SUM(CASE WHEN t.completed = 0 AND t.due_date < date('now') THEN 1 ELSE 0 END) as overdue_tasks,
    SUM(CASE WHEN t.completed = 0 THEN 1 ELSE 0 END) as open_tasks
FROM teams tm
LEFT JOIN team_memberships tmm ON tm.team_id = tmm.team_id
LEFT JOIN users u ON tmm.user_id = u.user_id
LEFT JOIN projects p ON tm.team_id = p.team_id
LEFT JOIN tasks t ON p.project_id = t.project_id
GROUP BY tm.team_id, tm.name;
