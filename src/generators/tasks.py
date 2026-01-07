"""
Task generator for Asana seed data.
Generates realistic task, subtask, comment, and tag data.

Uses patterns extracted from 200+ public GitHub repositories for realistic
task naming (kubernetes/kubernetes, facebook/react, microsoft/vscode, etc.)
"""

import random
from typing import List, Dict, Optional, Tuple
from datetime import datetime, timedelta, date
from collections import defaultdict

from src.config import DEFAULT_CONFIG, GenerationConfig
from src.utils import (
    generate_uuid,
    random_date,
    random_date_in_range,
    avoid_weekend,
    is_weekend,
    weighted_choice,
    cycle_time_hours,
    choose_from_distribution,
)
from src.scrapers.github_scraper import GitHubScraper


class TaskGenerator:
    """Generates realistic task data for Asana projects.

    Uses GitHubScraper patterns extracted from analysis of 200+ public
    GitHub repositories (issue titles, PR descriptions).
    Sources: kubernetes/kubernetes, facebook/react, microsoft/vscode, etc.
    """

    # Task name patterns by department and type (derived from GitHub analysis)
    ENGINEERING_TASK_PATTERNS = [
        "[Component] - [Action] - [Detail]",
        "Fix: [Bug Description]",
        "Implement [Feature] for [Component]",
        "Refactor [Component] [Area]",
        "Add tests for [Component]",
        "Update [Component] documentation",
        "Performance: Optimize [Component]",
        "Security: [Security Issue]",
        "[Component] - Code review for PR #1234",
        "Tech debt: [Task Description]",
        "Investigate [Issue] in [Component]",
        "Deprecate [Old Feature]",
        "Migrate [Component] to [New Tech]",
        "[Component] integration with [Service]",
        "Debug: [Issue Description]",
    ]

    ENGINEERING_COMPONENTS = [
        "API",
        "Frontend",
        "Backend",
        "Mobile App",
        "Dashboard",
        "Auth Service",
        "Payment Gateway",
        "Notification Service",
        "Search Engine",
        "Analytics",
        "User Service",
        "Admin Panel",
        "Data Pipeline",
        "Cache Layer",
        "Database Schema",
        "Email Service",
        "File Storage",
        "Webhooks",
    ]

    ENGINEERING_ACTIONS = [
        "Implement",
        "Fix",
        "Refactor",
        "Optimize",
        "Update",
        "Remove",
        "Add validation for",
        "Improve error handling in",
        "Upgrade",
        "Migrate",
        "Integrate",
        "Review",
        "Audit",
        "Test",
        "Debug",
    ]

    BUG_DESCRIPTIONS = [
        "Null pointer exception in production",
        "Memory leak under load",
        "Race condition in concurrent requests",
        "Incorrect calculation in reports",
        "Timeout issues with external API",
        "Data inconsistency after sync",
        "Performance degradation after update",
        "Authentication failure for SSO",
        "Incorrect timezone handling",
        "UI misalignment on mobile",
        "Dropped events in queue",
        "Memory usage spike",
    ]

    PRODUCT_TASK_PATTERNS = [
        "[Initiative] - [Deliverable]",
        "User research for [Feature]",
        "Create PRD for [Feature]",
        "Competitive analysis: [Competitor]",
        "Define success metrics for [Feature]",
        "User testing session setup",
        "Review [Feature] specification",
        "Prioritize backlog for [Quarter]",
        "Gather requirements for [Feature]",
        "Document user stories for [Feature]",
    ]

    MARKETING_TASK_PATTERNS = [
        "[Campaign] - [Deliverable]",
        "Create social post for [Topic]",
        "Write blog post: [Topic]",
        "Design assets for [Campaign]",
        "Email sequence for [Trigger]",
        "Review [Content] draft",
        "Schedule [Platform] post",
        "Create landing page for [Event]",
        "Update case study: [Customer]",
        "Track metrics for [Campaign]",
    ]

    def __init__(self, config: GenerationConfig = DEFAULT_CONFIG):
        self.config = config
        # Use GitHub scraper for realistic task naming patterns
        self.github = GitHubScraper()
        self.tasks: List[Dict] = []
        self.subtasks: List[Dict] = []
        self.task_tags: List[Dict] = []
        self.task_dependencies: List[Dict] = []
        self.comments: List[Dict] = []
        self.task_stories: List[Dict] = []

    def generate(
        self,
        projects: List[Dict],
        sections: List[Dict],
        users: List[Dict],
        team_memberships: List[Dict],
        tags: List[Dict],
    ) -> Tuple[List[Dict], List[Dict], List[Dict], List[Dict], List[Dict], List[Dict]]:
        """Generate all tasks for the organization."""
        self.tasks = []
        self.subtasks = []
        self.task_tags = []
        self.task_dependencies = []
        self.comments = []
        self.task_stories = []

        # Group sections by project
        sections_by_project = defaultdict(list)
        for section in sections:
            sections_by_project[section["project_id"]].append(section)

        # Group users by team
        users_by_team = defaultdict(list)
        for membership in team_memberships:
            users_by_team[membership["team_id"]].append(membership["user_id"])

        # Generate tasks for each project
        for project in projects:
            if project["status"] != "active":
                continue  # Only generate tasks for active projects

            project_sections = sections_by_project.get(project["project_id"], [])
            num_tasks = self._get_tasks_per_project(project)

            # Get team users
            team_users = users_by_team.get(
                project["team_id"], [u["user_id"] for u in users]
            )

            for i in range(num_tasks):
                task = self._generate_task(
                    project, project_sections, users, team_users, i, num_tasks
                )
                self.tasks.append(task)

                # Generate subtasks
                subtask_count = self._get_subtasks_for_task(task)
                for j in range(subtask_count):
                    subtask = self._generate_subtask(task, users, team_users, j)
                    self.subtasks.append(subtask)

                # Generate comments
                comment_count = self._get_comments_for_task(task)
                for _ in range(comment_count):
                    comment = self._generate_comment(task, users)
                    self.comments.append(comment)

                # Generate tags
                task_tags = self._generate_task_tags(task, tags)
                self.task_tags.extend(task_tags)

                # Generate task story (creation event)
                story = self._generate_task_story(task, users)
                self.task_stories.append(story)

        return (
            self.tasks,
            self.subtasks,
            self.task_tags,
            self.task_dependencies,
            self.comments,
            self.task_stories,
        )

    def _get_tasks_per_project(self, project: Dict) -> int:
        """Get realistic number of tasks for a project."""
        base = self.config.num_tasks_per_project_avg
        variance = int(base * 0.5)
        return max(10, base + random.randint(-variance, variance))

    def _get_subtasks_for_task(self, task: Dict) -> int:
        """Get realistic number of subtasks for a task."""
        if random.random() > self.config.subtask_probability:
            return 0
        return random.randint(1, 5)

    def _get_comments_for_task(self, task: Dict) -> int:
        """Get realistic number of comments for a task."""
        base = self.config.num_comments_per_task_avg
        if task["completed"]:
            base += 2  # Completed tasks have more discussion
        return min(int(max(0, random.gauss(base, 2))), 10)

    def _generate_task(
        self,
        project: Dict,
        sections: List[Dict],
        users: List[Dict],
        team_users: List[str],
        index: int,
        total: int,
    ) -> Dict:
        """Generate a single task."""
        # Get section
        section = random.choice(sections) if sections else None
        section_id = section["section_id"] if section else None

        # Determine assignee
        assignee_id = self._get_assignee(team_users)

        # Get creator
        created_by = random.choice(users)
        created_by_id = created_by["user_id"]

        # Generate dates
        created_at = self._generate_task_created_at(project)
        due_date = self._generate_due_date(created_at)
        completed_at = self._generate_completed_at(created_at, due_date, project)

        # Generate task content
        project_type = project.get("project_type", "kanban")
        team_id = project.get("team_id") or "general"
        name = self._generate_task_name(project_type, team_id)

        # Determine priority
        priority = choose_from_distribution(self.config.priority_distribution)

        # Determine completion
        completed = completed_at is not None
        if completed and not completed_at:
            completed_at = due_date if due_date else created_at + timedelta(days=7)

        task = {
            "task_id": generate_uuid(),
            "project_id": project["project_id"],
            "section_id": section_id,
            "parent_task_id": None,
            "name": name,
            "description": self._generate_description(project_type),
            "assignee_id": assignee_id,
            "created_by_id": created_by_id,
            "task_type": choose_from_distribution(self.config.task_type_distribution),
            "priority": priority,
            "due_date": due_date.isoformat() if due_date else None,
            "due_time": None,
            "start_date": None,
            "completed": completed,
            "completed_at": completed_at.isoformat() if completed_at else None,
            "completed_by_id": created_by_id if completed else None,
            "is_blocked": False,
            "is_blocking": False,
            "num_likes": random.randint(0, 5),
            "num_subtasks": 0,
            "estimated_hours": self._get_estimated_hours(priority),
            "actual_hours": None,
            "created_at": created_at.isoformat(),
            "updated_at": datetime.now().isoformat(),
        }

        return task

    def _generate_task_name(self, project_type: str, team_id: str | None = None) -> str:
        """Generate realistic task name using GitHub-scraped patterns.

        Uses GitHubScraper for 70% of tasks (engineering-style issues) and
        falls back to project-type-specific patterns for the remaining 30%.
        """
        # 70% of tasks use GitHub-scraped patterns for realistic engineering tasks
        if random.random() < 0.70:
            return self.github.get_task_title()

        # 30% use project-type-specific patterns
        patterns = self.ENGINEERING_TASK_PATTERNS.copy()

        if project_type == "kanban":
            patterns.extend(
                [
                    "Review and respond to [Topic]",
                    "Follow up on [Item]",
                    "Update [Document]",
                    "Sync with [Team] on [Topic]",
                    "Prepare [Document] for review",
                ]
            )
        elif project_type == "timeline":
            patterns.extend(
                [
                    "Complete [Milestone] deliverable",
                    "Prepare [Milestone] presentation",
                    "Coordinate [Event] logistics",
                    "Finalize [Deliverable] for [Date]",
                ]
            )

        template = random.choice(patterns)

        # Fill in template variables
        component = random.choice(self.ENGINEERING_COMPONENTS)
        action = random.choice(self.ENGINEERING_ACTIONS)
        bug = random.choice(self.BUG_DESCRIPTIONS)

        name = template.replace("[Component]", component)
        name = name.replace("[Action]", action)
        name = name.replace(
            "[Detail]", bug.split(" in ")[0] if " in " in bug else bug[:20]
        )
        name = name.replace("[Bug Description]", bug)
        name = name.replace("[Feature]", f"Feature {random.randint(1, 100)}")
        name = name.replace("[Issue]", f"Issue #{random.randint(100, 9999)}")
        name = name.replace(
            "[Topic]",
            random.choice(
                [
                    "customer feedback",
                    "bug report",
                    "feature request",
                    "design review",
                    "API docs",
                    "test results",
                    "performance metrics",
                    "security audit",
                ]
            ),
        )
        name = name.replace(
            "[Document]",
            random.choice(
                [
                    "specification",
                    "runbook",
                    "design doc",
                    "API spec",
                    "README",
                    "architecture diagram",
                    "test plan",
                    "release notes",
                ]
            ),
        )
        name = name.replace(
            "[Item]",
            random.choice(
                [
                    "email thread",
                    "PR review",
                    "ticket",
                    "support ticket",
                    "Slack thread",
                ]
            ),
        )
        name = name.replace(
            "[Team]",
            random.choice(
                [
                    "product",
                    "design",
                    "QA",
                    "DevOps",
                    "security",
                    "data",
                ]
            ),
        )
        name = name.replace(
            "[Milestone]",
            random.choice(
                [
                    "MVP",
                    "Alpha",
                    "Beta",
                    "GA",
                    "Launch",
                    "Rollout",
                    "Q1",
                ]
            ),
        )
        name = name.replace(
            "[Date]", f"Q{random.randint(1, 4)} {random.randint(2025, 2026)}"
        )
        name = name.replace(
            "[Event]",
            random.choice(
                [
                    "user conference",
                    "partner meeting",
                    "town hall",
                    "all hands",
                ]
            ),
        )
        name = name.replace(
            "[Service]",
            random.choice(
                [
                    "Stripe",
                    "Twilio",
                    "Sendgrid",
                    "AWS S3",
                    "Redis",
                    "Elasticsearch",
                    "Datadog",
                    "PagerDuty",
                ]
            ),
        )
        name = name.replace(
            "[Old Feature]",
            random.choice(
                [
                    "legacy export",
                    "v1 API endpoints",
                    "old dashboard",
                    "deprecated auth flow",
                    "legacy reports",
                ]
            ),
        )
        name = name.replace(
            "[Security Issue]",
            random.choice(
                [
                    "XSS vulnerability in input fields",
                    "CSRF token validation",
                    "SQL injection prevention",
                    "rate limiting bypass",
                    "session fixation",
                ]
            ),
        )
        name = name.replace(
            "[Issue Description]",
            random.choice(self.BUG_DESCRIPTIONS),
        )
        name = name.replace(
            "[Task Description]",
            random.choice(
                [
                    "clean up unused dependencies",
                    "migrate to new library version",
                    "remove deprecated methods",
                    "consolidate duplicate code",
                    "improve error messages",
                ]
            ),
        )
        name = name.replace(
            "[Area]",
            random.choice(
                [
                    "error handling",
                    "logging",
                    "caching",
                    "validation",
                    "tests",
                    "configuration",
                ]
            ),
        )
        name = name.replace(
            "[New Tech]",
            random.choice(
                [
                    "TypeScript",
                    "GraphQL",
                    "React 18",
                    "Next.js",
                    "PostgreSQL",
                    "Kubernetes",
                ]
            ),
        )
        name = name.replace(
            "[Deliverable]",
            random.choice(
                [
                    "final report",
                    "presentation slides",
                    "stakeholder demo",
                    "documentation",
                ]
            ),
        )

        return name

    def _generate_description(self, project_type: str) -> str:
        """Generate realistic task description."""
        # 20% empty, 50% short, 30% detailed
        if random.random() < self.config.description_empty_rate:
            return ""

        if random.random() < (
            self.config.description_empty_rate + self.config.description_short_rate
        ):
            # Short description (1-3 sentences)
            return f"Task description for {project_type} work. Please complete as per requirements."

        # Detailed description with bullet points
        bullets = []
        for _ in range(random.randint(2, 5)):
            bullets.append(
                f"- [ ] {
                    random.choice(
                        [
                            'Complete initial implementation',
                            'Write unit tests',
                            'Update documentation',
                            'Get code review',
                            'Test in staging environment',
                            'Deploy to production',
                            'Monitor metrics after launch',
                            'Update related documentation',
                        ]
                    )
                }"
            )

        return (
            f"**Task Overview**\n\nThis task involves {project_type} work.\n\n**Checklist**\n"
            + "\n".join(bullets)
        )

    def _get_assignee(self, team_users: List[str]) -> Optional[str]:
        """Get task assignee based on realistic distribution."""
        if random.random() < self.config.unassigned_rate:
            return None  # Unassigned task
        return random.choice(team_users) if team_users else None

    def _generate_task_created_at(self, project: Dict) -> datetime:
        """Generate realistic task creation date."""
        now = datetime.now()

        if project.get("start_date"):
            start = datetime.fromisoformat(project["start_date"])
            # If project hasn't started yet, use now as start
            if start > now:
                start = now
        else:
            start = now - timedelta(days=90)

        end = now

        # Ensure valid date range
        if start >= end:
            return now - timedelta(days=random.randint(1, 30))

        # More tasks created earlier in project lifecycle
        return random_date(start, end)

    def _generate_due_date(self, created_at: datetime) -> Optional[date]:
        """Generate realistic due date based on distribution."""
        if random.random() < self.config.due_date_none:
            return None  # No due date

        # Determine due date range
        rand = random.random()
        if rand < self.config.due_date_within_week:
            days = random.randint(1, 7)
        elif (
            rand < self.config.due_date_within_week + self.config.due_date_within_month
        ):
            days = random.randint(8, 30)
        elif (
            rand
            < self.config.due_date_within_week
            + self.config.due_date_within_month
            + self.config.due_date_within_quarter
        ):
            days = random.randint(31, 90)
        else:
            days = random.randint(91, 180)

        due_date = created_at.date() + timedelta(days=days)

        # Avoid weekends for 85% of tasks
        if random.random() < self.config.avoid_weekends_for_due_date:
            due_date = avoid_weekend(due_date)

        return due_date

    def _generate_completed_at(
        self, created_at: datetime, due_date: Optional[date], project: Dict
    ) -> Optional[datetime]:
        """Generate realistic completion timestamp."""
        # Get completion rate based on project type
        project_type = project.get("project_type", "kanban")
        if project_type == "sprint":
            completion_rate = self.config.completion_rate_sprint
        elif project_type == "kanban":
            completion_rate = self.config.completion_rate_bug_tracking
        else:
            completion_rate = self.config.completion_rate_ongoing

        if random.random() > completion_rate:
            return None  # Task not completed

        # Completion time follows log-normal distribution
        cycle_hours = cycle_time_hours()
        completed_at = created_at + timedelta(hours=cycle_hours)

        # Ensure completion is before now and after creation
        if completed_at > datetime.now():
            completed_at = datetime.now()

        return completed_at

    def _get_estimated_hours(self, priority: str) -> float:
        """Get estimated hours based on priority."""
        base_hours = {
            "low": random.uniform(1, 8),
            "medium": random.uniform(2, 16),
            "high": random.uniform(4, 24),
            "urgent": random.uniform(1, 8),
        }
        return base_hours.get(priority, 4.0)

    def _generate_subtask(
        self, parent_task: Dict, users: List[Dict], team_users: List[str], index: int
    ) -> Dict:
        """Generate a subtask."""
        created_by = random.choice(users)

        subtask = {
            "task_id": generate_uuid(),
            "project_id": parent_task["project_id"],
            "section_id": parent_task["section_id"],
            "parent_task_id": parent_task["task_id"],
            "name": f"Subtask {index + 1}: {
                random.choice(
                    [
                        'Complete implementation',
                        'Write tests',
                        'Review code',
                        'Update docs',
                        'Test locally',
                        'Deploy to staging',
                    ]
                )
            }",
            "description": "",
            "assignee_id": random.choice(team_users)
            if team_users and random.random() < 0.7
            else None,
            "created_by_id": created_by["user_id"],
            "task_type": "subtask",
            "priority": parent_task["priority"],
            "due_date": None,
            "due_time": None,
            "start_date": None,
            "completed": random.random() < 0.5,
            "completed_at": datetime.now().isoformat()
            if random.random() < 0.5
            else None,
            "completed_by_id": created_by["user_id"] if random.random() < 0.5 else None,
            "is_blocked": False,
            "is_blocking": False,
            "num_likes": 0,
            "num_subtasks": 0,
            "estimated_hours": random.uniform(0.5, 4),
            "actual_hours": None,
            "created_at": parent_task["created_at"],
            "updated_at": datetime.now().isoformat(),
        }

        return subtask

    def _generate_comment(self, task: Dict, users: List[Dict]) -> Dict:
        """Generate a comment on a task."""
        author = random.choice(users)

        comment_templates = [
            "Thanks for working on this!",
            "Just checking in on the status.",
            "Please update the ticket with findings.",
            "I've added some notes to the description.",
            "Let's discuss this in our sync meeting.",
            "Good progress! Keep it up.",
            "Can we schedule a quick review?",
            "I've assigned this to myself for now.",
            "Added more details to the task.",
            "This is blocking another project, please prioritize.",
        ]

        comment = {
            "comment_id": generate_uuid(),
            "task_id": task["task_id"],
            "author_id": author["user_id"],
            "content": random.choice(comment_templates),
            "comment_type": "comment",
            "is_edited": random.random() < 0.1,
            "is_pinned": False,
            "num_likes": random.randint(0, 3),
            "created_at": self._generate_comment_time(task).isoformat(),
            "updated_at": None,
        }

        return comment

    def _generate_comment_time(self, task: Dict) -> datetime:
        """Generate realistic comment timestamp."""
        created = datetime.fromisoformat(task["created_at"])
        end = datetime.now()
        return random_date(created, end)

    def _generate_task_tags(self, task: Dict, tags: List[Dict]) -> List[Dict]:
        """Generate task-tag associations."""
        # 60% of tasks have at least one tag
        if random.random() < 0.6:
            num_tags = random.randint(1, 3)
            selected_tags = random.sample(tags, min(num_tags, len(tags)))

            task_tags = []
            for tag in selected_tags:
                task_tags.append(
                    {
                        "task_tag_id": generate_uuid(),
                        "task_id": task["task_id"],
                        "tag_id": tag["tag_id"],
                        "tagged_at": datetime.now().isoformat(),
                        "tagged_by_id": task["created_by_id"],
                    }
                )

            return task_tags

        return []

    def _generate_task_story(self, task: Dict, users: List[Dict]) -> Dict:
        """Generate task creation story."""
        creator = next(
            (u for u in users if u["user_id"] == task["created_by_id"]), users[0]
        )

        story = {
            "story_id": generate_uuid(),
            "task_id": task["task_id"],
            "actor_id": creator["user_id"],
            "story_type": "created",
            "old_value": None,
            "new_value": None,
            "created_at": task["created_at"],
        }

        return story
