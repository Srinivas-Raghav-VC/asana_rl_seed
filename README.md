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
| `num_teams` | 80 | Number of teams |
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
├── .env.example           # Environment template
├── src/
│   ├── main.py            # Entry point
│   ├── config.py          # Configuration
│   ├── db.py              # Database management
│   ├── utils.py           # Utility functions
│   ├── scrapers/          # Data collection modules
│   ├── generators/        # Data generation modules
│   │   ├── users.py       # User generation
│   │   └── tasks.py       # Project/Task generation
│   └── models/            # Data models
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

The schema includes 13+ tables:
- `organizations` - Company/w workspace
- `teams` - Department/team groupings
- `users` - Employee accounts
- `team_memberships` - User-team relationships
- `projects` - Project boards
- `sections` - Project columns (To Do, In Progress, Done)
- `tasks` - Work items
- `subtasks` - Nested tasks
- `comments` - Discussion
- `custom_field_definitions` - Custom metadata schema
- `custom_field_values` - Task-level custom field values
- `tags` - Labels
- `task_tags` - Tag assignments

See `schema.sql` for full DDL with constraints and indexes.

## Dependencies

- Python 3.10+
- sqlite3 (built-in)
- See `requirements.txt` for full list

## API Keys

For enhanced content generation, configure:
- `OPENAI_API_KEY` - For LLM-generated task names/descriptions

## Output

The generated `output/asana_simulation.sqlite` database contains:
- Realistic user accounts with names, emails, job titles
- Teams organized by department
- Projects with proper lifecycle states
- Tasks with realistic distributions, dates, and completions
- Comments and activity histories
- Custom fields and tags

## Methodology

See documentation for detailed methodology including:
- Data sources (YC companies, census data, Asana templates)
- Distribution research (Anatomy of Work reports)
- LLM prompt templates
- Temporal consistency rules
- Referential integrity guarantees
