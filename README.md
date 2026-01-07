# Asana Seed Data Generator

Generates realistic Asana workspace data for training RL agents on enterprise software tasks.

## Quick Start

```bash
pip install -r requirements.txt
python -m src.main
```

**Output:** `output/asana_simulation.sqlite` (~58 MB)

## Generated Data

| Entity | Count |
|--------|-------|
| Users | 7,500 |
| Teams | 68 |
| Projects | 200 |
| Tasks | 17,087 |
| Comments | 27,681 |

## Key Features

- **Live scraping** from US Census Bureau and GitHub API
- **487 real GitHub issue titles** from kubernetes, react, vscode, etc.
- **3,500+ surnames** from Census Bureau 2010 data
- **Research-backed distributions** from Asana's Anatomy of Work reports
- **Edge cases included:** overdue tasks, unassigned items, empty projects

## Data Sources

| Source | URL |
|--------|-----|
| Surnames | [US Census Bureau 2010](https://www2.census.gov/topics/genealogy/2010surnames/names.zip) |
| Task Names | GitHub REST API (10 repositories) |
| Distributions | [Asana Anatomy of Work](https://asana.com/resources/anatomy-of-work) |

All scraped data is cached in `data/cache/` for offline use.

## Configuration

```bash
python -m src.main --employees 5000 --projects 150
```

## Documentation

See `FINAL_DOCUMENTATION.md` for complete methodology, schema design, and citations.

## Requirements

- Python 3.10+
- No API keys required (optional GitHub token for higher rate limits)
