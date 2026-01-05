# LLM Prompts for Enhanced Content Generation
#
# These prompts are designed for use with OpenAI-compatible APIs.
# Copy to prompts/ directory and configure OPENAI_API_KEY in .env
#
# Usage:
# from src.llm import generate_task_name, generate_description
#
# task_name = generate_task_name(
#     department="engineering",
#     project_type="sprint",
#     component="API",
#     temperature=0.8
# )

# =============================================================================
# TASK NAME PROMPTS
# =============================================================================

TASK_NAME_PROMPT_ENGINEERING = """You are generating a realistic task name for an engineering team at a B2B SaaS company.

Project Type: {project_type}
Component: {component}
Context: {additional_context}

Generate ONE task name following these patterns:
1. "[Component] - [Action] - [Detail]" (e.g., "API - Fix - Authentication Bug")
2. "Fix: [Bug Description]" (e.g., "Fix: Memory Leak in User Service")
3. "Implement [Feature] for [Component]" (e.g., "Implement Rate Limiting for API")
4. "Refactor [Component] [Area]" (e.g., "Refactor Database Layer - Query Optimization")

Requirements:
- Be specific and realistic
- Use professional engineering terminology
- 3-7 words total
- No quotes, no explanations

Output: Just the task name."""

TASK_NAME_PROMPT_PRODUCT = """You are generating a realistic task name for a product management team at a B2B SaaS company.

Initiative: {initiative}
Deliverable: {deliverable}
Context: {additional_context}

Generate ONE task name following these patterns:
1. "[Initiative] - [Deliverable]" (e.g., "User Onboarding - PRD Review")
2. "User research for [Feature]" (e.g., "User research for Dashboard v2")
3. "Define success metrics for [Feature]" (e.g., "Define success metrics for Export Feature")
4. "Create [Document Type] for [Feature]" (e.g., "Create PRD for Search Feature")

Requirements:
- Be specific and outcome-focused
- Use product management terminology
- 3-6 words total
- No quotes, no explanations

Output: Just the task name."""

TASK_NAME_PROMPT_MARKETING = """You are generating a realistic task name for a marketing team at a B2B SaaS company.

Campaign: {campaign}
Deliverable: {deliverable}
Context: {additional_context}

Generate ONE task name following these patterns:
1. "[Campaign] - [Deliverable]" (e.g., "Summer Campaign - Blog Posts")
2. "Create [Content Type] for [Topic]" (e.g., "Create Social Posts for Product Launch")
3. "Design assets for [Campaign]" (e.g., "Design assets for Q4 Campaign")
4. "Review [Content] draft" (e.g., "Review Email Sequence draft")

Requirements:
- Be action-oriented
- Use marketing terminology
- 3-6 words total
- No quotes, no explanations

Output: Just the task name."""

# =============================================================================
# TASK DESCRIPTION PROMPTS
# =============================================================================

TASK_DESCRIPTION_PROMPT = """Generate a realistic task description for a task at a B2B SaaS company.

Task: {task_name}
Task Type: {task_type}
Project: {project_name}
Department: {department}

Requirements:
- If task_type is "subtask": Generate 1-2 sentences
- If task_type is "task": 
  - 20% chance: Empty description (just acceptance criteria)
  - 50% chance: 1-3 sentences with context
  - 30% chance: Detailed with bullet point checklist

Format for detailed descriptions:
**Overview**
[Brief context about the task]

**Acceptance Criteria**
- [ ] [Criteria 1]
- [ ] [Criteria 2]
- [ ] [Criteria 3]

**Notes**
[Any additional context]

Output: Just the description text, no explanations."""

# =============================================================================
# COMMENT PROMPTS
# =============================================================================

COMMENT_PROMPT = """Generate a realistic comment for an Asana task.

Task: {task_name}
Comment Type: {comment_type}  # comment, status_update, question
Previous Comments: {prev_comments_context}

Generate ONE comment that sounds like a real workplace communication:
- Professional but conversational
- 1-3 sentences
- Could be asking for update, providing context, or giving feedback

Output: Just the comment text."""

# =============================================================================
# PROJECT NAME PROMPTS
# =============================================================================

PROJECT_NAME_PROMPT = """Generate a realistic project name for a {department} team at a B2B SaaS company.

Project Type: {project_type}
Quarter: Q{quarter}
Year: {year}

Generate ONE project name:
- Engineering: "Sprint {sprint_num} - {component}", "{Component} Release v{version}"
- Product: "Q{quarter} {Initiative} Goals", "{Initiative} Roadmap"
- Marketing: "{Campaign} Campaign {year}", "Q{quarter} Marketing Plan"
- Operations: "Annual {Department} Planning", "{Process} Improvement Initiative"

Requirements:
- Realistic and professional
- 3-8 words
- No quotes, no explanations

Output: Just the project name."""

# =============================================================================
# UTILITY FUNCTIONS
# =============================================================================


def get_task_name_prompt(department: str, project_type: str = "kanban") -> str:
    """Get the appropriate task name prompt for a department."""
    prompts = {
        "engineering": TASK_NAME_PROMPT_ENGINEERING,
        "product": TASK_NAME_PROMPT_PRODUCT,
        "marketing": TASK_NAME_PROMPT_MARKETING,
    }
    return prompts.get(department, prompts["engineering"]).format(
        project_type=project_type,
        component="Core",
        additional_context="Product development work",
    )


def get_description_prompt(
    task_name: str, task_type: str, project_name: str, department: str
) -> str:
    """Get the description prompt for a task."""
    return TASK_DESCRIPTION_PROMPT.format(
        task_name=task_name,
        task_type=task_type,
        project_name=project_name,
        department=department,
    )


# =============================================================================
# FEW-SHOT EXAMPLES
# =============================================================================

TASK_NAME_EXAMPLES = {
    "engineering": [
        ("component", "API", "action", "Fix", "detail", "Authentication Bug"),
        ("component", "Frontend", "action", "Implement", "detail", "Dark Mode Toggle"),
        ("component", "Database", "action", "Optimize", "detail", "Query Performance"),
        (
            "component",
            "Auth Service",
            "action",
            "Update",
            "detail",
            "Token Expiry Logic",
        ),
    ],
    "product": [
        ("initiative", "User Onboarding", "deliverable", "PRD Review"),
        ("initiative", "Mobile App v2", "deliverable", "User Research"),
        ("initiative", "Enterprise Features", "deliverable", "Success Metrics"),
    ],
    "marketing": [
        ("campaign", "Summer Product Launch", "deliverable", "Social Media Posts"),
        ("campaign", "Black Friday", "deliverable", "Email Sequence"),
        ("campaign", "Q1 Brand Awareness", "deliverable", "Blog Content"),
    ],
}
