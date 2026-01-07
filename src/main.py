"""
Main entry point for Asana seed data generation.
Optimized with batch inserts for faster performance.
"""

import argparse
import logging
import sys
from datetime import datetime
from pathlib import Path

from src.config import GenerationConfig, DEFAULT_CONFIG
from src.db import DatabaseManager
from src.utils import Timer, generate_uuid
from src.generators.users import UserGenerator, TeamGenerator
from src.generators.projects import ProjectGenerator
from src.generators.tasks import TaskGenerator
from src.generators.attachments import generate_attachments

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


class AsanaDataGenerator:
    """Orchestrates the complete data generation pipeline."""

    def __init__(self, config: GenerationConfig = DEFAULT_CONFIG):
        self.config = config
        self.db = DatabaseManager()

    def run(self, output_path: str = "output/asana_simulation.sqlite"):
        """Execute the full data generation pipeline."""
        logger.info("Starting Asana seed data generation...")

        # Step 1: Initialize database with schema
        self._init_database()

        # Step 2: Generate organization
        org_id = self._generate_organization()

        # Step 3: Generate teams
        teams = self._generate_teams(org_id)

        # Step 4: Generate users
        users = self._generate_users(org_id)

        # Step 5: Generate team memberships
        team_memberships = self._generate_team_memberships(users, teams)

        # Step 6: Generate custom field definitions
        custom_field_defs = self._generate_custom_field_definitions(org_id)

        # Step 7: Generate tags
        tags = self._generate_tags(org_id)

        # Step 8: Generate projects
        projects, sections, project_cf_links = self._generate_projects(
            org_id, teams, custom_field_defs
        )

        # Step 9: Generate tasks
        (tasks, subtasks, task_tags, task_dependencies, comments, task_stories) = (
            self._generate_tasks(projects, sections, users, team_memberships, tags)
        )

        # Step 10: Generate attachments for tasks
        all_tasks = tasks + subtasks
        attachments = generate_attachments(all_tasks, users, self.config)
        logger.info(f"Generated {len(attachments)} attachments")

        # Step 10a: Generate task followers
        task_followers = self._generate_task_followers(all_tasks, users)
        logger.info(f"Generated {len(task_followers)} task followers")

        # Step 10b: Generate task dependencies (only for parent tasks)
        task_dependencies = self._generate_task_dependencies(tasks)
        logger.info(f"Generated {len(task_dependencies)} task dependencies")

        # Step 11: Generate custom field values for tasks
        custom_field_values = self._generate_custom_field_values(
            tasks, custom_field_defs, project_cf_links
        )

        # Step 11: Insert all data with batch operations
        self._insert_all_data(
            teams,
            users,
            team_memberships,
            custom_field_defs,
            project_cf_links,
            tags,
            projects,
            sections,
            tasks,
            subtasks,
            task_tags,
            task_dependencies,
            comments,
            task_stories,
            custom_field_values,
            attachments,
            task_followers,
        )

        # Step 12: Generate project members
        project_members = self._generate_project_members(projects, users)
        self._insert_project_members(project_members)

        logger.info(f"Generation complete! Database: {output_path}")
        self._print_summary()

    def _init_database(self):
        """Initialize database with schema."""
        schema_path = Path(__file__).parent.parent / "schema.sql"
        self.db.connect()
        self.db.execute_script(str(schema_path))
        logger.info("Database schema loaded successfully")

    def _generate_organization(self) -> str:
        """Generate organization record."""
        org_id = generate_uuid()
        now = datetime.now().isoformat()

        self.db.execute(
            """INSERT INTO organizations
               (organization_id, name, is_organization, email_domain, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (org_id, "Acme Technologies", True, "acme.com", now, now),
        )

        logger.info(f"Generated organization: Acme Technologies (ID: {org_id})")
        return org_id

    def _generate_teams(self, org_id: str) -> list:
        """Generate teams."""
        generator = TeamGenerator(self.config)
        teams = generator.generate(org_id)
        logger.info(f"Generated {len(teams)} teams")
        return teams

    def _generate_users(self, org_id: str) -> list:
        """Generate users."""
        generator = UserGenerator(self.config)
        users = generator.generate(org_id, "acme.com")
        logger.info(f"Generated {len(users)} users")
        return users

    def _generate_team_memberships(self, users: list, teams: list) -> list:
        """Generate team membership records."""
        import random
        from src.utils import generate_uuid

        memberships = []
        users_by_dept = {}
        for user in users:
            dept = user.get("department", "engineering")
            if dept not in users_by_dept:
                users_by_dept[dept] = []
            users_by_dept[dept].append(user)

        for team in teams:
            dept = team.get("team_type", "engineering")
            team_users = users_by_dept.get(
                dept, users_by_dept.get("engineering", users)
            )

            # 80% of team members
            num_members = max(3, int(len(team_users) * 0.8))
            selected_users = random.sample(
                team_users, min(num_members, len(team_users))
            )

            for user in selected_users:
                memberships.append(
                    {
                        "membership_id": generate_uuid(),
                        "team_id": team["team_id"],
                        "user_id": user["user_id"],
                        "role": "member",
                        "is_team_lead": False,
                        "joined_at": datetime.now().isoformat(),
                    }
                )

        logger.info(f"Generated {len(memberships)} team memberships")
        return memberships

    def _generate_custom_field_definitions(self, org_id: str) -> list:
        """Generate custom field definitions."""
        from src.utils import generate_uuid

        fields = [
            {"name": "Priority", "type": "enum"},
            {"name": "Story Points", "type": "number"},
            {"name": "Sprint", "type": "text"},
            {"name": "Regression", "type": "enum"},
            {"name": "Customer Impact", "type": "enum"},
            {"name": "Effort Estimate", "type": "number"},
            {"name": "Target Release", "type": "text"},
            {"name": "Severity", "type": "enum"},
            {"name": "Verified in Production", "type": "enum"},
            {"name": "Code Review Status", "type": "enum"},
        ]

        custom_fields = []
        now = datetime.now().isoformat()
        for field in fields:
            cf_id = generate_uuid()
            custom_fields.append(
                {
                    "custom_field_id": cf_id,
                    "organization_id": org_id,
                    "name": field["name"],
                    "description": f"Custom field for {field['name'].lower()}",
                    "field_type": field["type"],
                    "is_global": True,
                    "precision": 0,
                    "currency_code": None,
                    "created_at": now,
                }
            )

        logger.info(f"Generated {len(custom_fields)} custom field definitions")
        return custom_fields

    def _generate_tags(self, org_id: str) -> list:
        """Generate tags."""
        from src.utils import generate_uuid

        tag_names = [
            ("bug", "red"),
            ("feature", "green"),
            ("enhancement", "blue"),
            ("documentation", "yellow"),
            ("urgent", "orange"),
            ("blocked", "purple"),
            ("ready for review", "teal"),
            ("wontfix", "gray"),
            ("duplicate", "pink"),
            ("tech debt", "brown"),
            ("security", "dark-red"),
            ("performance", "dark-blue"),
            ("accessibility", "dark-green"),
            ("i18n", "dark-purple"),
            ("a11y", "dark-teal"),
            ("backend", "light-blue"),
            ("frontend", "light-green"),
            ("mobile", "light-yellow"),
            ("api", "light-orange"),
            ("infrastructure", "light-red"),
            ("testing", "light-pink"),
        ]

        tags = []
        now = datetime.now().isoformat()
        for name, color in tag_names:
            tag_id = generate_uuid()
            tags.append(
                {
                    "tag_id": tag_id,
                    "organization_id": org_id,
                    "name": name,
                    "color": color,
                    "description": f"Tag for {name}",
                    "created_at": now,
                }
            )

        logger.info(f"Generated {len(tags)} tags")
        return tags

    def _generate_projects(
        self, org_id: str, teams: list, custom_field_defs: list
    ) -> tuple:
        """Generate projects."""
        generator = ProjectGenerator(self.config)
        projects, sections, project_cf_links = generator.generate(
            org_id, teams, custom_field_defs
        )
        logger.info(f"Generated {len(projects)} projects, {len(sections)} sections")
        return projects, sections, project_cf_links

    def _generate_tasks(
        self,
        projects: list,
        sections: list,
        users: list,
        team_memberships: list,
        tags: list,
    ) -> tuple:
        """Generate tasks."""
        generator = TaskGenerator(self.config)
        return generator.generate(projects, sections, users, team_memberships, tags)

    def _generate_project_members(self, projects: list, users: list) -> list:
        """Generate project membership records."""
        import random
        from src.utils import generate_uuid

        project_members = []
        now = datetime.now().isoformat()

        for project in projects:
            if project["status"] != "active":
                continue

            # 10-30 members per project
            num_members = random.randint(10, min(30, len(users)))
            selected_users = random.sample(users, min(num_members, len(users)))

            for user in selected_users:
                project_members.append(
                    {
                        "project_member_id": generate_uuid(),
                        "project_id": project["project_id"],
                        "user_id": user["user_id"],
                        "role": "editor",
                        "added_at": now,
                    }
                )

        logger.info(f"Generated {len(project_members)} project memberships")
        return project_members

    def _generate_task_followers(self, tasks: list, users: list) -> list:
        """Generate task follower records.

        ~25% of tasks have 1-5 followers (people interested in the task).
        """
        import random
        from src.utils import generate_uuid

        task_followers = []

        for task in tasks:
            # 25% of tasks have followers
            if random.random() > 0.25:
                continue

            num_followers = random.randint(1, min(5, len(users)))
            selected_users = random.sample(users, min(num_followers, len(users)))

            # Don't include assignee as follower (they're automatically following)
            task_created_at = task.get("created_at", datetime.now().isoformat())

            for user in selected_users:
                if user["user_id"] != task.get("assignee_id"):
                    task_followers.append({
                        "follower_id": generate_uuid(),
                        "task_id": task["task_id"],
                        "user_id": user["user_id"],
                        "followed_at": task_created_at,
                    })

        return task_followers

    def _generate_task_dependencies(self, tasks: list) -> list:
        """Generate task dependency records.

        ~10% of tasks block another task (dependency relationship).
        """
        import random
        from src.utils import generate_uuid
        from datetime import datetime

        task_dependencies = []

        # Group tasks by project
        tasks_by_project = {}
        for task in tasks:
            pid = task.get("project_id")
            if pid:
                if pid not in tasks_by_project:
                    tasks_by_project[pid] = []
                tasks_by_project[pid].append(task)

        for project_id, project_tasks in tasks_by_project.items():
            if len(project_tasks) < 2:
                continue

            # 10% of tasks in this project have a dependency
            num_deps = max(1, int(len(project_tasks) * 0.10))

            for _ in range(num_deps):
                # Pick two different tasks
                blocking_task, dependent_task = random.sample(project_tasks, 2)

                # Ensure no duplicate dependencies
                dep_key = (dependent_task["task_id"], blocking_task["task_id"])
                existing_keys = {(d["dependent_task_id"], d["blocking_task_id"])
                                for d in task_dependencies}

                if dep_key not in existing_keys:
                    task_dependencies.append({
                        "dependency_id": generate_uuid(),
                        "dependent_task_id": dependent_task["task_id"],
                        "blocking_task_id": blocking_task["task_id"],
                        "created_at": datetime.now().isoformat(),
                    })

        return task_dependencies

    def _generate_custom_field_values(
        self, tasks: list, custom_field_defs: list, project_cf_links: list
    ) -> list:
        """Generate custom field values for tasks."""
        import random
        from src.utils import generate_uuid

        # Build mapping: project_id -> list of custom_field_ids
        project_cf_map = {}
        for link in project_cf_links:
            proj_id = link["project_id"]
            if proj_id not in project_cf_map:
                project_cf_map[proj_id] = []
            project_cf_map[proj_id].append(link["custom_field_id"])

        # Build mapping: custom_field_id -> field_type
        cf_type_map = {
            cf["custom_field_id"]: cf["field_type"] for cf in custom_field_defs
        }

        # Build mapping: task_id -> project_id
        task_project_map = {t["task_id"]: t["project_id"] for t in tasks}

        # Generate values for each task
        values = []
        now = datetime.now().isoformat()

        for task in tasks:
            task_id = task["task_id"]
            project_id = task_project_map.get(task_id)

            if project_id and project_id in project_cf_map:
                cf_ids = project_cf_map[project_id]

                # 70% of tasks have custom field values populated
                if random.random() < 0.7:
                    for cf_id in cf_ids:
                        field_type = cf_type_map.get(cf_id, "text")
                        value = self._generate_cf_value(field_type)
                        values.append(
                            {
                                "value_id": generate_uuid(),
                                "task_id": task_id,
                                "custom_field_id": cf_id,
                                "text_value": value["text"],
                                "number_value": value["number"],
                                "enum_value_id": value["enum"],
                                "date_value": value["date"],
                                "people_value": value["people"],
                                "created_at": now,
                                "updated_at": now,
                            }
                        )

        logger.info(f"Generated {len(values)} custom field values")
        return values

    def _generate_cf_value(self, field_type: str) -> dict:
        """Generate a value for a specific field type."""
        import random
        from datetime import datetime, timedelta

        result = {
            "text": None,
            "number": None,
            "enum": None,
            "date": None,
            "people": None,
        }

        if field_type == "text":
            texts = ["Sprint 42", "Q1 Release", "Bug Bash", "Tech Debt", "RFC"]
            result["text"] = random.choice(texts)
        elif field_type == "number":
            result["number"] = random.choice([1, 2, 3, 5, 8, 13, 21])
        elif field_type == "enum":
            # Return placeholder - would need enum options mapping
            result["enum"] = None
        elif field_type == "date":
            days = random.randint(-30, 30)
            result["date"] = (datetime.now() + timedelta(days=days)).date().isoformat()
        elif field_type == "people":
            result["people"] = None  # Would be JSON array of user_ids

        return result

    def _insert_all_data(
        self,
        teams: list,
        users: list,
        team_memberships: list,
        custom_field_defs: list,
        project_cf_links: list,
        tags: list,
        projects: list,
        sections: list,
        tasks: list,
        subtasks: list,
        task_tags: list,
        task_dependencies: list,
        comments: list,
        task_stories: list,
        custom_field_values: list = None,
        attachments: list = None,
        task_followers: list = None,
    ):
        """Insert all generated data using batch operations for performance."""

        logger.info("Inserting teams...")
        team_data = [
            (
                t["team_id"],
                t["organization_id"],
                t["name"],
                t["description"],
                t["team_type"],
                t["visibility"],
                t["created_at"],
                t["updated_at"],
            )
            for t in teams
        ]
        self.db.executemany(
            """INSERT INTO teams
               (team_id, organization_id, name, description, team_type, visibility, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            team_data,
        )

        logger.info("Inserting users...")
        user_data = [
            (
                u["user_id"],
                u["organization_id"],
                u["email"],
                u["first_name"],
                u["last_name"],
                u["job_title"],
                u["department"],
                u["seniority_level"],
                u["is_active"],
                u["timezone"],
                u["created_at"],
                u["updated_at"],
                u["last_active_at"],
            )
            for u in users
        ]
        self.db.executemany(
            """INSERT INTO users
               (user_id, organization_id, email, first_name, last_name, job_title,
                department, seniority_level, is_active, timezone, created_at,
                updated_at, last_active_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            user_data,
        )

        logger.info("Inserting team memberships...")
        membership_data = [
            (
                m["membership_id"],
                m["team_id"],
                m["user_id"],
                m["role"],
                m["is_team_lead"],
                m["joined_at"],
            )
            for m in team_memberships
        ]
        self.db.executemany(
            """INSERT INTO team_memberships
               (membership_id, team_id, user_id, role, is_team_lead, joined_at)
               VALUES (?, ?, ?, ?, ?, ?)""",
            membership_data,
        )

        logger.info("Inserting custom field definitions...")
        cf_data = [
            (
                cf["custom_field_id"],
                cf["organization_id"],
                cf["name"],
                cf["description"],
                cf["field_type"],
                cf["is_global"],
                cf["precision"],
                cf["currency_code"],
                cf["created_at"],
            )
            for cf in custom_field_defs
        ]
        self.db.executemany(
            """INSERT INTO custom_field_definitions
               (custom_field_id, organization_id, name, description, field_type,
                is_global, precision, currency_code, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            cf_data,
        )

        logger.info("Inserting tags...")
        tag_data = [
            (
                t["tag_id"],
                t["organization_id"],
                t["name"],
                t["color"],
                t["description"],
                t["created_at"],
            )
            for t in tags
        ]
        self.db.executemany(
            "INSERT INTO tags (tag_id, organization_id, name, color, description, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            tag_data,
        )

        logger.info("Inserting projects...")
        project_data = [
            (
                p["project_id"],
                p["organization_id"],
                p["team_id"],
                p["name"],
                p["description"],
                p["color"],
                p["icon"],
                p["project_type"],
                p["status"],
                p["privacy"],
                p["owner_id"],
                p["start_date"],
                p["due_date"],
                p["created_at"],
                p["updated_at"],
                p["archived_at"],
            )
            for p in projects
        ]
        self.db.executemany(
            """INSERT INTO projects
               (project_id, organization_id, team_id, name, description, color, icon,
                project_type, status, privacy, owner_id, start_date, due_date,
                created_at, updated_at, archived_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            project_data,
        )

        logger.info("Inserting sections...")
        section_data = [
            (
                s["section_id"],
                s["project_id"],
                s["name"],
                s["position"],
                s["created_at"],
            )
            for s in sections
        ]
        self.db.executemany(
            "INSERT INTO sections (section_id, project_id, name, position, created_at) VALUES (?, ?, ?, ?, ?)",
            section_data,
        )

        logger.info("Inserting project custom field links...")
        pcf_data = [
            (
                l["project_custom_field_id"],
                l["project_id"],
                l["custom_field_id"],
                l["is_required"],
                l["position"],
            )
            for l in project_cf_links
        ]
        self.db.executemany(
            """INSERT INTO project_custom_fields
               (project_custom_field_id, project_id, custom_field_id, is_required, position)
               VALUES (?, ?, ?, ?, ?)""",
            pcf_data,
        )

        logger.info(f"Inserting {len(tasks)} tasks and {len(subtasks)} subtasks...")
        task_data = [
            (
                t["task_id"],
                t["project_id"],
                t["section_id"],
                t["parent_task_id"],
                t["name"],
                t["description"],
                t["assignee_id"],
                t["created_by_id"],
                t["task_type"],
                t["priority"],
                t["due_date"],
                t["due_time"],
                t["start_date"],
                t["completed"],
                t["completed_at"],
                t["completed_by_id"],
                t["is_blocked"],
                t["is_blocking"],
                t["num_likes"],
                t["num_subtasks"],
                t["estimated_hours"],
                t["actual_hours"],
                t["created_at"],
                t["updated_at"],
            )
            for t in tasks + subtasks
        ]
        self.db.executemany(
            """INSERT INTO tasks
               (task_id, project_id, section_id, parent_task_id, name, description,
                assignee_id, created_by_id, task_type, priority, due_date, due_time,
                start_date, completed, completed_at, completed_by_id, is_blocked,
                is_blocking, num_likes, num_subtasks, estimated_hours, actual_hours,
                created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            task_data,
        )

        if task_tags:
            logger.info("Inserting task tags...")
            task_tag_data = [
                (
                    tt["task_tag_id"],
                    tt["task_id"],
                    tt["tag_id"],
                    tt["tagged_at"],
                    tt["tagged_by_id"],
                )
                for tt in task_tags
            ]
            self.db.executemany(
                "INSERT INTO task_tags (task_tag_id, task_id, tag_id, tagged_at, tagged_by_id) VALUES (?, ?, ?, ?, ?)",
                task_tag_data,
            )

        if comments:
            logger.info("Inserting comments...")
            comment_data = [
                (
                    c["comment_id"],
                    c["task_id"],
                    c["author_id"],
                    c["content"],
                    c["comment_type"],
                    c["is_edited"],
                    c["is_pinned"],
                    c["num_likes"],
                    c["created_at"],
                    c["updated_at"],
                )
                for c in comments
            ]
            self.db.executemany(
                """INSERT INTO comments
                   (comment_id, task_id, author_id, content, comment_type, is_edited,
                    is_pinned, num_likes, created_at, updated_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                comment_data,
            )

        if task_stories:
            logger.info("Inserting task stories...")
            story_data = [
                (
                    s["story_id"],
                    s["task_id"],
                    s["actor_id"],
                    s["story_type"],
                    s["old_value"],
                    s["new_value"],
                    s["created_at"],
                )
                for s in task_stories
            ]
            self.db.executemany(
                """INSERT INTO task_stories
                   (story_id, task_id, actor_id, story_type, old_value, new_value, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                story_data,
            )

        # Insert custom field values
        if custom_field_values:
            logger.info("Inserting custom field values...")
            cfv_data = [
                (
                    v["value_id"],
                    v["task_id"],
                    v["custom_field_id"],
                    v["text_value"],
                    v["number_value"],
                    v["enum_value_id"],
                    v["date_value"],
                    v["people_value"],
                    v["created_at"],
                    v["updated_at"],
                )
                for v in custom_field_values
            ]
            self.db.executemany(
                """INSERT INTO custom_field_values
                   (value_id, task_id, custom_field_id, text_value, number_value,
                    enum_value_id, date_value, people_value, created_at, updated_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                cfv_data,
            )

        # Insert attachments
        if attachments:
            logger.info(f"Inserting {len(attachments)} attachments...")
            attach_data = [
                (
                    a["attachment_id"],
                    a["task_id"],
                    a["uploaded_by_id"],
                    a["name"],
                    a["file_type"],
                    a["file_size"],
                    a["url"],
                    a["created_at"],
                )
                for a in attachments
            ]
            self.db.executemany(
                """INSERT INTO attachments
                   (attachment_id, task_id, uploaded_by_id, name, file_type,
                    file_size, url, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                attach_data,
            )

        # Insert task followers
        if task_followers:
            logger.info(f"Inserting {len(task_followers)} task followers...")
            follower_data = [
                (
                    f["follower_id"],
                    f["task_id"],
                    f["user_id"],
                    f["followed_at"],
                )
                for f in task_followers
            ]
            self.db.executemany(
                """INSERT INTO task_followers
                   (follower_id, task_id, user_id, followed_at)
                   VALUES (?, ?, ?, ?)""",
                follower_data,
            )

        # Insert task dependencies
        if task_dependencies:
            logger.info(f"Inserting {len(task_dependencies)} task dependencies...")
            dep_data = [
                (
                    d["dependency_id"],
                    d["dependent_task_id"],
                    d["blocking_task_id"],
                    d["created_at"],
                )
                for d in task_dependencies
            ]
            self.db.executemany(
                """INSERT INTO task_dependencies
                   (dependency_id, dependent_task_id, blocking_task_id, created_at)
                   VALUES (?, ?, ?, ?)""",
                dep_data,
            )

        logger.info("Data insertion complete!")

    def _insert_project_members(self, project_members: list):
        """Insert project member records."""
        if project_members:
            logger.info("Inserting project members...")
            pm_data = [
                (
                    pm["project_member_id"],
                    pm["project_id"],
                    pm["user_id"],
                    pm["role"],
                    pm["added_at"],
                )
                for pm in project_members
            ]
            self.db.executemany(
                """INSERT INTO project_members
                   (project_member_id, project_id, user_id, role, added_at)
                   VALUES (?, ?, ?, ?, ?)""",
                pm_data,
            )

    def _print_summary(self):
        """Print generation summary."""
        tables = [
            "organizations",
            "teams",
            "users",
            "team_memberships",
            "projects",
            "sections",
            "tasks",
            "comments",
            "tags",
            "task_tags",
            "custom_field_definitions",
            "custom_field_values",
            "task_stories",
            "attachments",
            "task_followers",
            "task_dependencies",
            "project_members",
        ]

        logger.info("\n" + "=" * 50)
        logger.info("GENERATION SUMMARY")
        logger.info("=" * 50)

        for table in tables:
            try:
                count = self.db.get_count(table)
                logger.info(f"  {table}: {count:,}")
            except Exception as e:
                logger.info(f"  {table}: N/A ({e})")

        logger.info("=" * 50)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Generate realistic Asana seed data")
    parser.add_argument(
        "--employees",
        "-e",
        type=int,
        default=DEFAULT_CONFIG.num_employees,
        help="Number of employees (default: 7500)",
    )
    parser.add_argument(
        "--projects",
        "-p",
        type=int,
        default=DEFAULT_CONFIG.num_projects,
        help="Number of projects (default: 200)",
    )
    parser.add_argument(
        "--output",
        "-o",
        type=str,
        default="output/asana_simulation.sqlite",
        help="Output database path",
    )

    args = parser.parse_args()

    # Create custom config
    config = GenerationConfig(
        num_employees=args.employees,
        num_projects=args.projects,
    )

    # Run generation
    generator = AsanaDataGenerator(config)
    generator.run(args.output)


if __name__ == "__main__":
    main()
