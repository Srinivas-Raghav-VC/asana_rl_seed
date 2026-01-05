"""
Project generator for Asana seed data.
Generates realistic project and section data with proper distributions.
"""

import random
from typing import List, Dict, Optional, Tuple
from datetime import datetime, timedelta, date

from src.config import DEFAULT_CONFIG, GenerationConfig
from src.utils import (
    generate_uuid,
    generate_project_color,
    generate_project_icon,
    weighted_choice,
)


class ProjectGenerator:
    """Generates realistic project data for Asana workspace."""

    PROJECT_NAME_TEMPLATES = {
        "engineering": {
            "sprint": [
                "Sprint {sprint_num} - {component}",
                "{component} Release {version}",
                "{component} Q{quarter} Milestone",
                "{action} {component} - Sprint {sprint_num}",
            ],
            "kanban": [
                "{component} Backlog",
                "{component} Tech Debt",
                "{component} Bugs",
                "{component} Features",
            ],
            "timeline": [
                "{component} Rollout",
                "{component} Infrastructure Upgrade",
                "{component} Migration Project",
            ],
        },
        "product": {
            "sprint": [
                "Q{quarter} Product Goals - {initiative}",
                "{initiative} Discovery",
                "{initiative} PRD Review",
                "{initiative} Launch Preparation",
            ],
            "kanban": [
                "Product Backlog",
                "Feature Requests",
                "User Research",
                "Competitive Analysis",
            ],
            "timeline": [
                "Product Roadmap - {quarter}",
                "{initiative} Planning",
                "Launch Checklist - {initiative}",
            ],
        },
        "marketing": {
            "sprint": [
                "{campaign} Campaign - Week {week}",
                "{campaign} Content Sprint",
                "Launch - {product}",
            ],
            "kanban": [
                "Content Calendar",
                "Social Media Queue",
                "Blog Posts",
                "Email Marketing",
            ],
            "timeline": [
                "{campaign} Campaign Planning",
                "Q{quarter} Marketing Goals",
                "Annual Planning",
                "Conference - {event}",
            ],
        },
        "sales": {
            "sprint": [
                "Q{quarter} Pipeline Review",
                "Enterprise Deal - {account}",
            ],
            "kanban": [
                "Pipeline Management",
                "Outreach Campaigns",
                "Account Planning",
                "Demo Requests",
            ],
            "timeline": [
                "Annual Sales Planning",
                "Q{quarter} Targets",
                "Sales Kickoff",
            ],
        },
        "operations": {
            "sprint": [
                "Weekly Operations Review",
                "Process Improvement Sprint",
            ],
            "kanban": [
                "HR Requests",
                "Finance Tasks",
                "Legal Review",
                "Facilities",
            ],
            "timeline": [
                "Annual Budget Planning",
                "Audit Preparation",
                "Compliance Review",
            ],
        },
        "design": {
            "sprint": [
                "{project} Design Sprint",
                "Design Review - {project}",
                "{project} Prototype Review",
            ],
            "kanban": [
                "Design System",
                "Brand Assets",
                "UX Research",
                "Design Concepts",
            ],
            "timeline": [
                "Brand Refresh",
                "Design System Launch",
                "Website Redesign",
            ],
        },
    }

    COMPONENT_TEMPLATES = [
        "API",
        "Frontend",
        "Backend",
        "Mobile App",
        "Dashboard",
        "Analytics",
        "Auth",
        "Payments",
        "Notifications",
        "Search",
        "Reports",
        "Settings",
        "User Profile",
        "Admin Panel",
        "Integrations",
        "Data Pipeline",
        "Infrastructure",
        "Monitoring",
        "Testing",
        "Documentation",
    ]

    ACTION_VERBS = [
        "Implement",
        "Refactor",
        "Optimize",
        "Update",
        "Fix",
        "Migrate",
        "Integrate",
        "Deprecate",
        "Enhance",
        "Redesign",
        "Review",
        "Audit",
    ]

    def __init__(self, config: GenerationConfig = DEFAULT_CONFIG):
        self.config = config
        self.projects: List[Dict] = []
        self.sections: List[Dict] = []
        self.project_custom_field_links: List[Dict] = []

    def generate(
        self, organization_id: str, teams: List[Dict], custom_field_defs: List[Dict]
    ) -> Tuple[List[Dict], List[Dict], List[Dict]]:
        """Generate all projects and sections."""
        self.projects = []
        self.sections = []
        self.project_custom_field_links = []

        num_projects = self.config.num_projects

        for i in range(num_projects):
            project = self._generate_project(organization_id, teams, i, num_projects)
            self.projects.append(project)

            # Generate sections for this project
            project_sections = self._generate_sections(project["project_id"])
            self.sections.extend(project_sections)

            # Link custom fields to project
            project_cf_links = self._link_custom_fields(
                project["project_id"], custom_field_defs, project["project_type"]
            )
            self.project_custom_field_links.extend(project_cf_links)

        return self.projects, self.sections, self.project_custom_field_links

    def _generate_project(
        self, organization_id: str, teams: List[Dict], index: int, total: int
    ) -> Dict:
        """Generate a single project."""
        team = random.choice(teams) if teams else None
        team_id = team["team_id"] if team else None
        team_type = team["team_type"] if team else "engineering"

        project_type = self._get_project_type_for_team(team_type)
        status = self._determine_project_status()
        start_date, due_date = self._generate_project_dates(status, project_type)

        project = {
            "project_id": generate_uuid(),
            "organization_id": organization_id,
            "team_id": team_id,
            "name": self._generate_project_name(team_type, project_type, index),
            "description": self._generate_description(team_type, project_type),
            "color": generate_project_color(),
            "icon": generate_project_icon(),
            "project_type": project_type,
            "status": status,
            "privacy": self._get_privacy(),
            "owner_id": None,
            "start_date": start_date.isoformat() if start_date else None,
            "due_date": due_date.isoformat() if due_date else None,
            "created_at": self._get_random_created_at(project_type).isoformat(),
            "updated_at": datetime.now().isoformat(),
            "archived_at": None,
        }

        return project

    def _get_project_type_for_team(self, team_type: str) -> str:
        """Get appropriate project type for team."""
        type_weights = {
            "engineering": {"sprint": 0.6, "kanban": 0.3, "timeline": 0.1},
            "product": {"kanban": 0.5, "sprint": 0.3, "timeline": 0.2},
            "design": {"sprint": 0.4, "kanban": 0.4, "timeline": 0.2},
            "marketing": {"kanban": 0.5, "timeline": 0.4, "sprint": 0.1},
            "sales": {"kanban": 0.7, "timeline": 0.2, "sprint": 0.1},
            "operations": {"kanban": 0.6, "timeline": 0.3, "sprint": 0.1},
        }
        weights = type_weights.get(
            team_type, {"kanban": 0.5, "sprint": 0.3, "timeline": 0.2}
        )
        return weighted_choice(list(weights.keys()), list(weights.values()))

    def _determine_project_status(self) -> str:
        """Determine project status based on realistic distribution."""
        return weighted_choice(
            ["active", "active", "active", "on_hold", "archived", "completed"],
            [0.65, 0.15, 0.05, 0.05, 0.05, 0.05],
        )

    def _generate_project_dates(
        self, status: str, project_type: str
    ) -> Tuple[Optional[date], Optional[date]]:
        """Generate realistic project start and due dates."""
        now = datetime.now().date()

        if status == "archived":
            end_days = random.randint(30, 180)
            start_days = end_days + random.randint(30, 365)
            return now - timedelta(days=start_days), now - timedelta(days=end_days)
        elif status == "completed":
            end_days = random.randint(7, 84)
            start_days = end_days + random.randint(14, 90)
            return now - timedelta(days=start_days), now - timedelta(days=end_days)
        elif status == "on_hold":
            start_days = random.randint(14, 56)
            return now - timedelta(days=start_days), now + timedelta(
                days=random.randint(7, 30)
            )
        else:
            duration = random.randint(14, 90)
            start_days = random.randint(-30, 14)
            return now - timedelta(days=start_days), now + timedelta(days=duration)

    def _generate_project_name(
        self, team_type: str, project_type: str, index: int
    ) -> str:
        """Generate realistic project name."""
        team_templates = self.PROJECT_NAME_TEMPLATES.get(
            team_type, self.PROJECT_NAME_TEMPLATES["engineering"]
        )

        templates_list = team_templates.get(
            project_type, team_templates.get("kanban", [])
        )

        if isinstance(templates_list, dict):
            templates_list = list(templates_list.values())
        elif isinstance(templates_list, str):
            templates_list = [templates_list]

        if not templates_list:
            templates_list = ["Project {index}"]

        template = random.choice(templates_list)

        name = template.format(
            sprint_num=(index % 12) + 1,
            component=random.choice(self.COMPONENT_TEMPLATES),
            version=f"2.{random.randint(1, 10)}.0",
            quarter=(datetime.now().month - 1) // 3 + 1,
            action=random.choice(self.ACTION_VERBS),
            initiative=self._get_initiative_name(team_type),
            campaign=self._get_campaign_name(),
            product=self._get_product_name(),
            event=self._get_event_name(),
            week=random.randint(1, 52),
            account=f"Account-{random.randint(100, 999)}",
            index=index + 1,
            project=random.choice(self.COMPONENT_TEMPLATES),
        )

        return name

    def _get_initiative_name(self, team_type: str) -> str:
        """Generate initiative names."""
        initiatives = {
            "engineering": [
                "Platform Modernization",
                "Performance Optimization",
                "Security Hardening",
            ],
            "product": ["User Onboarding", "Enterprise Features", "Mobile Experience"],
            "marketing": ["Brand Awareness", "Lead Generation", "Customer Retention"],
        }
        return random.choice(
            initiatives.get(team_type, ["Q1 Goals", "Strategic Initiative"])
        )

    def _get_campaign_name(self) -> str:
        """Generate marketing campaign names."""
        return random.choice(
            [
                "Summer Sale",
                "Product Launch",
                "Black Friday",
                "Cyber Monday",
                "New Feature Release",
                "Customer Appreciation",
                "Webinar Series",
                "E-book Launch",
                "Podcast Sponsorship",
                "Conference Presence",
            ]
        )

    def _get_product_name(self) -> str:
        """Generate product names."""
        return random.choice(
            [
                "Dashboard Pro",
                "Analytics Suite",
                "Team Workspace",
                "Enterprise Hub",
                "Mobile App",
                "API Gateway",
                "Integration Platform",
                "Reporting Tool",
            ]
        )

    def _get_event_name(self) -> str:
        """Generate event names."""
        return random.choice(
            [
                "Tech Summit",
                "Customer Conference",
                "Partner Meeting",
                "User Group",
                "Annual Kickoff",
                "All Hands",
                "Team Offsite",
            ]
        )

    def _generate_description(self, team_type: str, project_type: str) -> str:
        """Generate project description."""
        descriptions = {
            "sprint": f"Two-week sprint for {team_type} deliverables. Focused on key milestones and feature development.",
            "kanban": f"Continuous {team_type} work queue. Tasks flow through standard review process.",
            "timeline": f"Multi-week initiative with defined milestones and deliverables.",
        }
        return descriptions.get(project_type, descriptions["kanban"])

    def _get_privacy(self) -> str:
        """Get project privacy setting."""
        return weighted_choice(["team", "public", "private"], [0.7, 0.2, 0.1])

    def _get_random_created_at(self, project_type: str) -> datetime:
        """Generate random project creation date."""
        days_back = random.randint(30, 730)
        return datetime.now() - timedelta(days=days_back)

    def _generate_sections(self, project_id: str) -> List[Dict]:
        """Generate sections for a project."""
        section_names = ["To Do", "In Progress", "Done"]
        sections = []

        for i, name in enumerate(section_names):
            sections.append(
                {
                    "section_id": generate_uuid(),
                    "project_id": project_id,
                    "name": name,
                    "position": i,
                    "created_at": datetime.now().isoformat(),
                }
            )

        return sections

    def _link_custom_fields(
        self, project_id: str, custom_field_defs: List[Dict], project_type: str
    ) -> List[Dict]:
        """Link custom fields to a project."""
        num_fields = random.randint(3, min(6, len(custom_field_defs)))
        selected_fields = random.sample(custom_field_defs, num_fields)

        links = []
        for i, field in enumerate(selected_fields):
            links.append(
                {
                    "project_custom_field_id": generate_uuid(),
                    "project_id": project_id,
                    "custom_field_id": field["custom_field_id"],
                    "is_required": i < 2,
                    "position": i,
                }
            )

        return links
