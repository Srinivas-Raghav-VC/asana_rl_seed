"""
Attachment generator for Asana seed data.
Generates realistic file attachment metadata for tasks.
"""

import random
from typing import List, Dict
from datetime import datetime, timedelta

from src.config import DEFAULT_CONFIG, GenerationConfig
from src.utils import generate_uuid


# Realistic file types and their characteristics
FILE_TYPES = {
    "documents": {
        "extensions": [".pdf", ".docx", ".doc", ".txt", ".md", ".rtf"],
        "mime_types": {
            ".pdf": "application/pdf",
            ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            ".doc": "application/msword",
            ".txt": "text/plain",
            ".md": "text/markdown",
            ".rtf": "application/rtf",
        },
        "size_range": (10_000, 5_000_000),  # 10KB - 5MB
        "name_patterns": [
            "PRD_{feature}.pdf",
            "Design_Spec_{component}.docx",
            "Meeting_Notes_{date}.md",
            "Requirements_{project}.pdf",
            "Technical_Spec_{feature}.docx",
            "Release_Notes_v{version}.md",
            "Runbook_{component}.pdf",
            "Architecture_{component}.docx",
        ],
    },
    "images": {
        "extensions": [".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp"],
        "mime_types": {
            ".png": "image/png",
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".gif": "image/gif",
            ".svg": "image/svg+xml",
            ".webp": "image/webp",
        },
        "size_range": (50_000, 10_000_000),  # 50KB - 10MB
        "name_patterns": [
            "Screenshot_{date}.png",
            "Mockup_{feature}.png",
            "Diagram_{component}.svg",
            "UI_Design_{screen}.png",
            "Error_Screenshot_{id}.png",
            "Wireframe_{feature}.png",
            "Logo_{variant}.svg",
            "Icon_{name}.png",
        ],
    },
    "spreadsheets": {
        "extensions": [".xlsx", ".xls", ".csv"],
        "mime_types": {
            ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            ".xls": "application/vnd.ms-excel",
            ".csv": "text/csv",
        },
        "size_range": (5_000, 50_000_000),  # 5KB - 50MB
        "name_patterns": [
            "Data_Export_{date}.csv",
            "Analytics_Report_{quarter}.xlsx",
            "Budget_{year}.xlsx",
            "User_Research_{project}.xlsx",
            "Test_Results_{feature}.csv",
            "Metrics_{date}.csv",
        ],
    },
    "presentations": {
        "extensions": [".pptx", ".ppt", ".key"],
        "mime_types": {
            ".pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation",
            ".ppt": "application/vnd.ms-powerpoint",
            ".key": "application/x-iwork-keynote-sffkey",
        },
        "size_range": (500_000, 100_000_000),  # 500KB - 100MB
        "name_patterns": [
            "Presentation_{topic}.pptx",
            "Demo_Deck_{feature}.pptx",
            "Quarterly_Review_{quarter}.pptx",
            "Product_Update_{date}.pptx",
            "Onboarding_{topic}.pptx",
        ],
    },
    "code": {
        "extensions": [".zip", ".tar.gz", ".json", ".yaml", ".yml"],
        "mime_types": {
            ".zip": "application/zip",
            ".tar.gz": "application/gzip",
            ".json": "application/json",
            ".yaml": "text/yaml",
            ".yml": "text/yaml",
        },
        "size_range": (1_000, 10_000_000),  # 1KB - 10MB
        "name_patterns": [
            "config_{env}.json",
            "export_{date}.zip",
            "backup_{component}.tar.gz",
            "schema_{version}.json",
            "settings_{env}.yaml",
            "api_spec_{version}.json",
        ],
    },
}

# Distribution of file types (weighted)
FILE_TYPE_WEIGHTS = {
    "documents": 0.35,
    "images": 0.30,
    "spreadsheets": 0.15,
    "presentations": 0.10,
    "code": 0.10,
}


class AttachmentGenerator:
    """Generates realistic attachment metadata for tasks."""

    def __init__(self, config: GenerationConfig = DEFAULT_CONFIG):
        self.config = config

    def generate_for_task(
        self,
        task: Dict,
        users: List[Dict],
        max_attachments: int = 3,
    ) -> List[Dict]:
        """Generate attachments for a single task."""
        # Only 15% of tasks have attachments
        if random.random() > self.config.num_attachments_per_task_prob:
            return []

        num_attachments = random.randint(1, max_attachments)
        attachments = []

        for _ in range(num_attachments):
            attachment = self._generate_attachment(task, users)
            attachments.append(attachment)

        return attachments

    def _generate_attachment(self, task: Dict, users: List[Dict]) -> Dict:
        """Generate a single attachment."""
        # Select file type based on weights
        file_type = random.choices(
            list(FILE_TYPE_WEIGHTS.keys()),
            weights=list(FILE_TYPE_WEIGHTS.values()),
            k=1,
        )[0]

        type_config = FILE_TYPES[file_type]

        # Select extension and get mime type
        extension = random.choice(type_config["extensions"])
        mime_type = type_config["mime_types"].get(extension, "application/octet-stream")

        # Generate filename
        name_template = random.choice(type_config["name_patterns"])
        filename = self._fill_filename_template(name_template, extension)

        # Generate file size
        min_size, max_size = type_config["size_range"]
        file_size = random.randint(min_size, max_size)

        # Select uploader (usually task creator or assignee)
        uploader = self._select_uploader(task, users)

        # Generate upload timestamp (after task creation)
        created_at = self._generate_upload_time(task)

        return {
            "attachment_id": generate_uuid(),
            "task_id": task["task_id"],
            "uploaded_by_id": uploader["user_id"]
            if uploader
            else task["created_by_id"],
            "name": filename,
            "file_type": mime_type,
            "file_size": file_size,
            "url": f"https://asana-attachments.s3.amazonaws.com/{generate_uuid()}/{filename}",
            "created_at": created_at.isoformat(),
        }

    def _fill_filename_template(self, template: str, extension: str) -> str:
        """Fill in filename template variables."""
        now = datetime.now()

        replacements = {
            "{feature}": random.choice(
                ["Dashboard", "Auth", "Search", "API", "Mobile"]
            ),
            "{component}": random.choice(["Frontend", "Backend", "Database", "Cache"]),
            "{date}": now.strftime("%Y%m%d"),
            "{project}": random.choice(["ProjectA", "Sprint42", "Q4Release"]),
            "{version}": f"{random.randint(1, 5)}.{random.randint(0, 10)}.{random.randint(0, 20)}",
            "{quarter}": f"Q{((now.month - 1) // 3) + 1}_{now.year}",
            "{year}": str(now.year),
            "{topic}": random.choice(["Overview", "Status", "Review", "Planning"]),
            "{screen}": random.choice(["Home", "Settings", "Profile", "Dashboard"]),
            "{id}": str(random.randint(1000, 9999)),
            "{name}": random.choice(["arrow", "check", "close", "menu", "user"]),
            "{variant}": random.choice(["dark", "light", "primary", "secondary"]),
            "{env}": random.choice(["dev", "staging", "prod"]),
        }

        result = template
        for key, value in replacements.items():
            result = result.replace(key, value)

        # Ensure correct extension
        if not result.endswith(extension):
            base = result.rsplit(".", 1)[0] if "." in result else result
            result = base + extension

        return result

    def _select_uploader(self, task: Dict, users: List[Dict]) -> Dict:
        """Select who uploaded the attachment."""
        # 70% chance it's the assignee, 30% someone else
        if task.get("assignee_id") and random.random() < 0.7:
            for user in users:
                if user["user_id"] == task["assignee_id"]:
                    return user

        return random.choice(users) if users else None

    def _generate_upload_time(self, task: Dict) -> datetime:
        """Generate realistic upload timestamp."""
        task_created = datetime.fromisoformat(task["created_at"])
        now = datetime.now()

        # Upload happens 0-14 days after task creation
        max_days = min(14, (now - task_created).days) if now > task_created else 0
        if max_days <= 0:
            return task_created

        days_offset = random.randint(0, max_days)
        return task_created + timedelta(days=days_offset, hours=random.randint(0, 23))


def generate_attachments(
    tasks: List[Dict],
    users: List[Dict],
    config: GenerationConfig = DEFAULT_CONFIG,
) -> List[Dict]:
    """Convenience function to generate attachments for all tasks."""
    generator = AttachmentGenerator(config)
    all_attachments = []

    for task in tasks:
        attachments = generator.generate_for_task(task, users)
        all_attachments.extend(attachments)

    return all_attachments
