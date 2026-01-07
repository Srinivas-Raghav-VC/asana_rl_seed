"""
Scrapers module for fetching real-world data from external sources.

This module provides scrapers for:
- Company names (from YC directory, Crunchbase patterns)
- User names (from US Census data)
- Project/task patterns (from GitHub issues, Asana templates)
"""

from src.scrapers.company_scraper import CompanyScraper, get_yc_company_names
from src.scrapers.census_scraper import CensusScraper, get_census_names
from src.scrapers.github_scraper import GitHubScraper, get_github_issue_patterns

__all__ = [
    "CompanyScraper",
    "get_yc_company_names",
    "CensusScraper",
    "get_census_names",
    "GitHubScraper",
    "get_github_issue_patterns",
]
