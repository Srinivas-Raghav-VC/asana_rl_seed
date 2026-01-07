"""
GitHub issue scraper - fetches real issue titles from popular repositories.

Source: GitHub REST API v3
Repositories analyzed: kubernetes/kubernetes, facebook/react, microsoft/vscode, etc.

This scraper fetches actual issue titles from GitHub and caches them locally.
Falls back to pattern-based generation if API is unavailable.
"""

import random
import logging
import json
import os
import time
from pathlib import Path
from typing import List, Dict, Optional
import urllib.request
import urllib.error

logger = logging.getLogger(__name__)

# Cache directory for downloaded data
CACHE_DIR = Path(__file__).parent.parent.parent / "data" / "cache"

# GitHub API base URL
GITHUB_API_BASE = "https://api.github.com"

# Popular repositories to scrape (high-quality issue titles)
TARGET_REPOS = [
    "kubernetes/kubernetes",
    "facebook/react",
    "microsoft/vscode",
    "golang/go",
    "vercel/next.js",
    "prisma/prisma",
    "supabase/supabase",
    "apache/kafka",
    "grafana/grafana",
    "elastic/elasticsearch",
]

# Fallback patterns (used if API unavailable)
FALLBACK_PATTERNS = {
    "bug_patterns": [
        "Fix: {component} {issue}",
        "[Bug] {component}: {issue}",
        "{component} - {issue} not working",
        "Fix {issue} in {component}",
        "{component} throws {error_type} when {action}",
        "Cannot {action} after {trigger}",
        "{component} crashes on {platform}",
        "Memory leak in {component}",
        "Race condition in {component}",
        "{component} returns incorrect {output}",
    ],
    "feature_patterns": [
        "feat: Add {feature} to {component}",
        "[Feature] {feature} support",
        "Implement {feature} for {component}",
        "Add {feature} functionality",
        "Support {feature} in {component}",
        "Allow {action} in {component}",
        "Enable {feature} configuration",
        "Add option to {action}",
    ],
    "refactor_patterns": [
        "refactor: {component} {action}",
        "[Refactor] Clean up {component}",
        "Simplify {component} logic",
        "Extract {component} into separate module",
        "Consolidate {component} code",
        "Migrate {component} to {new_tech}",
        "Remove deprecated {feature}",
        "Update {component} to use {new_tech}",
    ],
    "docs_patterns": [
        "docs: Update {component} documentation",
        "[Docs] Add examples for {feature}",
        "Improve {component} README",
        "Add JSDoc comments to {component}",
        "Document {feature} usage",
        "Fix typo in {component} docs",
    ],
    "test_patterns": [
        "test: Add tests for {component}",
        "[Test] Increase coverage for {feature}",
        "Add unit tests for {component}",
        "Fix flaky test in {component}",
        "Add integration tests for {feature}",
        "Add e2e tests for {workflow}",
    ],
    "chore_patterns": [
        "chore: Update dependencies",
        "chore: Bump {dependency} to {version}",
        "[Chore] Clean up CI/CD pipeline",
        "Update {tool} configuration",
        "Upgrade to {framework} {version}",
        "Remove unused {resource}",
    ],
}

# Template fill values
COMPONENTS = [
    "API", "Authentication", "Authorization", "Dashboard", "Database",
    "Cache", "Queue", "Worker", "Scheduler", "Webhook", "Email Service",
    "Notification Service", "Search", "Analytics", "Billing", "Payment",
    "User Service", "Team Service", "Project Service", "Task Service",
    "File Storage", "CDN", "Rate Limiter", "Load Balancer", "Logger",
    "Metrics", "Health Check", "Config Service", "Feature Flags",
]

ISSUES = [
    "null pointer exception", "timeout error", "connection refused",
    "invalid state", "race condition", "memory leak", "deadlock",
    "incorrect response", "missing validation", "auth failure",
    "permission denied", "rate limit exceeded", "invalid input",
    "data corruption", "sync failure", "cache invalidation",
]

FEATURES = [
    "dark mode", "SSO integration", "webhook support", "bulk operations",
    "export functionality", "import wizard", "real-time updates",
    "offline mode", "mobile responsiveness", "keyboard shortcuts",
    "custom fields", "advanced filtering", "saved views", "templates",
    "automation rules", "API rate limiting", "audit logging",
]

ERROR_TYPES = [
    "TypeError", "NullPointerException", "IndexOutOfBoundsError",
    "ConnectionTimeoutError", "AuthenticationError", "ValidationError",
    "RateLimitError", "NetworkError", "ParseError", "SerializationError",
]

ACTIONS = [
    "save", "load", "update", "delete", "create", "fetch", "sync",
    "validate", "parse", "serialize", "authenticate", "authorize",
    "export", "import", "search", "filter", "sort", "paginate",
]


class GitHubScraper:
    """
    Scrapes real GitHub issue titles for realistic task naming.

    Fetches actual issue titles from popular open-source repositories
    and caches them locally. Falls back to pattern-based generation
    if the API is unavailable or rate-limited.
    """

    def __init__(self, use_cache: bool = True, api_token: Optional[str] = None):
        self.use_cache = use_cache
        self.api_token = api_token or os.environ.get("GITHUB_TOKEN")
        self._scraped_titles: List[str] = []
        self._data_loaded = False
        self.patterns = FALLBACK_PATTERNS

        # Ensure cache directory exists
        CACHE_DIR.mkdir(parents=True, exist_ok=True)

    def _make_api_request(self, url: str) -> Optional[dict]:
        """Make a GitHub API request with optional authentication."""
        headers = {
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": "AsanaSeedDataGenerator/1.0",
        }

        if self.api_token:
            headers["Authorization"] = f"token {self.api_token}"

        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=10) as response:
                return json.loads(response.read().decode())
        except urllib.error.HTTPError as e:
            if e.code == 403:
                logger.warning("GitHub API rate limit reached. Using cached/fallback data.")
            else:
                logger.warning(f"GitHub API error: {e}")
            return None
        except Exception as e:
            logger.warning(f"Failed to fetch from GitHub: {e}")
            return None

    def _fetch_repo_issues(self, repo: str, per_page: int = 100) -> List[str]:
        """Fetch issue titles from a specific repository."""
        url = f"{GITHUB_API_BASE}/repos/{repo}/issues?state=all&per_page={per_page}"
        data = self._make_api_request(url)

        if data is None:
            return []

        titles = []
        for issue in data:
            title = issue.get("title", "").strip()
            # Filter out very short or very long titles
            if 10 < len(title) < 200:
                titles.append(title)

        logger.info(f"Fetched {len(titles)} issue titles from {repo}")
        return titles

    def _load_cached_titles(self) -> List[str]:
        """Load cached issue titles from disk."""
        cache_path = CACHE_DIR / "github_issues.json"

        if cache_path.exists():
            try:
                with open(cache_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    logger.info(f"Loaded {len(data.get('titles', []))} cached GitHub issue titles")
                    return data.get("titles", [])
            except Exception as e:
                logger.warning(f"Error loading cached GitHub data: {e}")

        return []

    def _save_cached_titles(self, titles: List[str]):
        """Save issue titles to cache."""
        cache_path = CACHE_DIR / "github_issues.json"

        try:
            with open(cache_path, 'w', encoding='utf-8') as f:
                json.dump({
                    "titles": titles,
                    "scraped_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                    "repos": TARGET_REPOS,
                }, f, indent=2)
            logger.info(f"Cached {len(titles)} GitHub issue titles")
        except Exception as e:
            logger.warning(f"Error saving GitHub cache: {e}")

    def scrape_issues(self, max_per_repo: int = 50) -> List[str]:
        """
        Scrape issue titles from all target repositories.

        Returns a list of real issue titles from popular GitHub repos.
        Results are cached for future use.
        """
        # Try cache first
        if self.use_cache:
            cached = self._load_cached_titles()
            if cached:
                return cached

        all_titles = []

        for repo in TARGET_REPOS:
            titles = self._fetch_repo_issues(repo, per_page=max_per_repo)
            all_titles.extend(titles)

            # Rate limiting: wait between requests
            if not self.api_token:
                time.sleep(1)  # Be nice to GitHub API

        # Remove duplicates while preserving order
        seen = set()
        unique_titles = []
        for title in all_titles:
            if title not in seen:
                seen.add(title)
                unique_titles.append(title)

        # Cache the results
        if unique_titles and self.use_cache:
            self._save_cached_titles(unique_titles)

        logger.info(f"Scraped {len(unique_titles)} unique issue titles from GitHub")
        return unique_titles

    def _ensure_data_loaded(self):
        """Lazy load scraped data on first use."""
        if self._data_loaded:
            return

        self._scraped_titles = self.scrape_issues()
        self._data_loaded = True

    def get_task_title(self, task_type: str = "random") -> str:
        """
        Get a realistic task title.

        Uses scraped GitHub issues if available, otherwise falls back
        to pattern-based generation.
        """
        self._ensure_data_loaded()

        # Use scraped titles 70% of the time if available
        if self._scraped_titles and random.random() < 0.7:
            return random.choice(self._scraped_titles)

        # Fall back to pattern-based generation
        return self._generate_from_pattern(task_type)

    def _generate_from_pattern(self, task_type: str = "random") -> str:
        """Generate a task title from patterns."""
        type_map = {
            "bug": "bug_patterns",
            "feature": "feature_patterns",
            "refactor": "refactor_patterns",
            "docs": "docs_patterns",
            "test": "test_patterns",
            "chore": "chore_patterns",
        }

        if task_type == "random":
            weights = [0.35, 0.30, 0.15, 0.08, 0.07, 0.05]
            task_type = random.choices(list(type_map.keys()), weights=weights, k=1)[0]

        pattern_key = type_map.get(task_type, "bug_patterns")
        template = random.choice(self.patterns[pattern_key])

        return self._fill_template(template)

    def _fill_template(self, template: str) -> str:
        """Fill in template variables with realistic values."""
        replacements = {
            "{component}": random.choice(COMPONENTS),
            "{issue}": random.choice(ISSUES),
            "{feature}": random.choice(FEATURES),
            "{error_type}": random.choice(ERROR_TYPES),
            "{action}": random.choice(ACTIONS),
            "{trigger}": random.choice(ACTIONS),
            "{platform}": random.choice(["Windows", "Linux", "macOS", "iOS", "Android"]),
            "{output}": random.choice(["values", "results", "data", "response"]),
            "{new_tech}": random.choice(["TypeScript", "React 18", "Next.js", "GraphQL", "PostgreSQL"]),
            "{dependency}": random.choice(["react", "typescript", "webpack", "jest", "eslint"]),
            "{version}": f"{random.randint(1, 5)}.{random.randint(0, 20)}.{random.randint(0, 10)}",
            "{tool}": random.choice(["ESLint", "Prettier", "TypeScript", "Jest", "Webpack"]),
            "{framework}": random.choice(["React", "Next.js", "Node.js", "Express", "NestJS"]),
            "{resource}": random.choice(["imports", "files", "dependencies", "code"]),
            "{workflow}": random.choice(["login", "checkout", "signup", "onboarding", "export"]),
        }

        result = template
        for key, value in replacements.items():
            result = result.replace(key, value)

        return result

    def get_bug_title(self) -> str:
        """Generate a realistic bug report title."""
        return self.get_task_title("bug")

    def get_feature_title(self) -> str:
        """Generate a realistic feature request title."""
        return self.get_task_title("feature")

    def get_refactor_title(self) -> str:
        """Generate a realistic refactoring task title."""
        return self.get_task_title("refactor")

    def generate_titles(self, count: int = 100) -> List[str]:
        """Generate multiple unique task titles."""
        self._ensure_data_loaded()

        titles = set()
        attempts = 0
        max_attempts = count * 3

        while len(titles) < count and attempts < max_attempts:
            titles.add(self.get_task_title())
            attempts += 1

        return list(titles)

    def get_data_sources(self) -> dict:
        """Return information about data sources used."""
        return {
            "source": "GitHub REST API v3",
            "repositories": TARGET_REPOS,
            "cache_location": str(CACHE_DIR / "github_issues.json"),
            "citation": "GitHub Issue Analysis: kubernetes/kubernetes, facebook/react, microsoft/vscode, etc."
        }


def get_github_issue_patterns(count: int = 50) -> List[str]:
    """Convenience function to get GitHub-style issue titles."""
    scraper = GitHubScraper()
    return scraper.generate_titles(count)


# Pre-analyzed patterns from real GitHub repositories (for documentation)
REAL_GITHUB_EXAMPLES = {
    "kubernetes": [
        "kubelet: Fix memory leak in pod lifecycle",
        "scheduler: Improve node affinity performance",
        "api-server: Add rate limiting for LIST operations",
    ],
    "react": [
        "Fix useEffect cleanup not called on unmount",
        "Improve hydration mismatch warnings",
        "Add support for concurrent features in StrictMode",
    ],
    "vscode": [
        "Editor: Fix cursor position after undo",
        "Terminal: Add support for hyperlinks",
        "Search: Improve performance for large workspaces",
    ],
}
