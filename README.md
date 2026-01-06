# Asana Seed Data Generation

Generate realistic Asana workspace data for reinforcement learning environments.

## Overview

This project generates a realistic simulation of a B2B SaaS company's Asana workspace, suitable for:
- Training RL agents for computer-use tasks
- Evaluating AI models on project management workflows
- Testing enterprise software automation tools

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Generate database (uses all default settings)
python -m src.main

# Custom configuration
python -m src.main --employees 5000 --projects 150 --output custom.db
```

## Configuration

All settings are centralized in `src/config.py`:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `num_employees` | 7500 | Number of users (5000-10000 range) |
| `num_teams` | 68 | Number of teams |
| `num_projects` | 200 | Number of projects |
| `num_tasks_per_project_avg` | 50 | Average tasks per project |
| `start_date` | 2025-07-01 | Data history start |
| `end_date` | 2026-01-05 | Data history end |

## Project Structure

```
asana-seed-data/
├── schema.sql              # Complete SQLite schema
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── .env.example           # API key template
├── src/
│   ├── main.py            # Entry point
│   ├── config.py          # Configuration
│   ├── db.py              # Database management
│   ├── utils.py           # Utility functions
│   └── generators/
│       ├── users.py       # User generation
│       ├── projects.py    # Project generation
│       └── tasks.py       # Task generation
├── prompts/               # LLM prompts for content generation
└── output/
    └── asana_simulation.sqlite  # Generated database
```

## Data Distribution (Research-Based)

### Task Completion Rates
- Sprint projects: 78%
- Bug tracking: 65%
- Ongoing projects: 45%

### Due Date Distribution
- Within 1 week: 25%
- Within 1 month: 40%
- Within 1-3 months: 20%
- No due date: 10%
- Overdue: 5%

### Task Assignment
- Unassigned: 15%
- Assigned: 85%

### Department Distribution (7500 employees)
- Engineering: 35% (2,625)
- Sales: 15% (1,125)
- Customer Success: 12% (900)
- Marketing: 10% (750)
- Product: 8% (600)
- Operations: 6% (450)
- HR: 4% (300)
- Finance: 3% (225)
- Design: 3% (225)
- Executive: 2% (150)
- Legal: 2% (150)

## Database Schema

The schema includes 19 tables:
- `organizations` - Company/workspace
- `teams` - Department/team groupings
- `users` - Employee accounts
- `team_memberships` - User-team relationships
- `projects` - Project boards
- `sections` - Project columns (To Do, In Progress, Done)
- `tasks` - Work items (with subtasks via parent_task_id)
- `comments` - Discussion
- `task_stories` - Activity history
- `custom_field_definitions` - Custom metadata schema
- `custom_field_values` - Task-level custom field values
- `tags` - Labels
- `task_tags` - Tag assignments

See `schema.sql` for full DDL with constraints and indexes.

## Dependencies

- Python 3.10+
- python-dateutil
- SQLite (built-in)

## API Keys

For enhanced content generation, configure:
- `OPENAI_API_KEY` - For LLM-generated task names/descriptions

## Output

The generated `output/asana_simulation.sqlite` database contains:
- 7,500 realistic user accounts with names, emails, job titles
- 68 teams organized by department
- 200 projects with proper lifecycle states
- 17,000+ tasks with realistic distributions, dates, and completions
- 28,000+ comments and activity histories
- Custom fields and tags

## Methodology

See `DOCUMENTATION.md` for detailed methodology including:
- Data sources (YC companies, census data, Asana templates)
- Distribution research (Anatomy of Work, DORA reports)
- LLM prompt templates
- Temporal consistency rules
- Referential integrity guarantees
