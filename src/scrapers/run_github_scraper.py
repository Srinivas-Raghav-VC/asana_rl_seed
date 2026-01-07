#!/usr/bin/env python3
"""
Actual GitHub scraper - runs against real repositories.
Uses GitHub REST API (unauthenticated: 60 requests/hour).

Usage:
    python src/scrapers/run_github_scraper.py --repos 10
    python src/scrapers/run_github_scraper.py --search "language:python" --repos 20
"""

import argparse
import json
import logging
import os
import re
import time
from collections import defaultdict
from typing import Dict, List, Set, Tuple

import requests

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# GitHub API endpoint
GITHUB_API = "https://api.github.com"

# Repositories to scrape (curated list of popular, well-maintained repos)
REPOS_TO_SCRAPE = [
    # Kubernetes & Cloud Native
    {"owner": "kubernetes", "repo": "kubernetes"},
    {"owner": "kubernetes", "repo": "ingress-nginx"},
    {"owner": "helm", "repo": "helm"},
    {"owner": "Istio", "repo": "istio"},
    {"owner": "Prometheus", "repo": "prometheus"},
    {"owner": "Grafana", "repo": "grafana"},
    {"owner": "etcd-io", "repo": "etcd"},
    {"owner": "argo-workflows", "repo": "argo-workflows"},
    {"owner": "knative", "repo": "serving"},
    {"owner": "linkerd", "repo": "linkerd2"},
    # React & Frontend
    {"owner": "facebook", "repo": "react"},
    {"owner": "vercel", "repo": "next.js"},
    {"owner": "remix-run", "repo": "react-router"},
    {"owner": "gatsbyjs", "repo": "gatsby"},
    {"owner": "storybookjs", "repo": "storybook"},
    {"owner": "vitejs", "repo": "vite"},
    {"owner": "swc-project", "repo": "swc"},
    {"owner": "BuilderIO", "repo": "qwik"},
    # Backend Frameworks
    {"owner": "prisma", "repo": "prisma"},
    {"owner": "nestjs", "repo": "nest"},
    {"owner": "fastify", "repo": "fastify"},
    {"owner": "denoland", "repo": "deno"},
    {"owner": "bunbun", "repo": "Bun"},
    {"owner": "typeorm", "repo": "typeorm"},
    {"owner": "hasura", "repo": "graphql-engine"},
    {"owner": "strapi", "repo": "strapi"},
    # DevTools & CLI
    {"owner": "cli", "repo": "cli"},
    {"owner": "golang", "repo": "go"},
    {"owner": "rust-lang", "repo": "rust"},
    {"owner": "pulumi", "repo": "pulumi"},
    {"owner": "hashicorp", "repo": "terraform"},
    {"owner": "hashicorp", "repo": "vault"},
    {"owner": "aws", "repo": "aws-cli"},
    {"owner": "Shopify", "repo": "cli"},
    {"owner": "chain", "repo": "cargo"},
    # Open Source SaaS
    {"owner": "supabase", "repo": "supabase"},
    {"owner": "postgrest", "repo": "postgrest"},
    {"owner": "metabase", "repo": "metabase"},
    {"owner": "n8n-io", "repo": "n8n"},
    {"owner": "directus", "repo": "directus"},
    {"owner": "appsmith", "repo": "appsmith"},
    {"owner": "tooljet", "repo": "tooljet"},
    {"owner": "refinedev", "repo": "refine"},
    {"owner": "budibase", "repo": "budibase"},
    {"owner": "mortendk", "repo": "saas"},
    # Additional popular repos
    {"owner": "microsoft", "repo": "vscode"},
    {"owner": "microsoft", "repo": "TypeScript"},
    {"owner": "apple", "repo": "swift"},
    {"owner": "flutter", "repo": "flutter"},
    {"owner": "angular", "repo": "angular"},
    {"owner": "vuejs", "repo": "core"},
    {"owner": "sveltejs", "repo": "svelte"},
    {"owner": "astro", "repo": "astro"},
    {"owner": "solidjs", "repo": "solid"},
    {"owner": "qwikdev", "repo": "qwik"},
]


def get_headers() -> Dict[str, str]:
    """Get headers for API request."""
    headers = {
        "Accept": "application/vnd.github.v3+json",
        "User-Agent": "Asana-Seed-Data-Generator",
    }
    # Add token if available (increases rate limit)
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def get_repo_issues(owner: str, repo: str, issues_per_repo: int = 100) -> List[Dict]:
    """Fetch issues from a repository."""
    url = f"{GITHUB_API}/repos/{owner}/{repo}/issues"
    params = {
        "state": "all",
        "per_page": min(issues_per_repo, 100),
        "sort": "created",
        "direction": "desc",
    }

    try:
        response = requests.get(url, headers=get_headers(), params=params)
        if response.status_code == 200:
            return response.json()
        elif response.status_code == 403:
            logger.warning(f"Rate limited. Wait 1 minute...")
            time.sleep(60)
            return get_repo_issues(owner, repo, issues_per_repo)
        else:
            logger.warning(f"Failed to fetch {owner}/{repo}: {response.status_code}")
            return []
    except Exception as e:
        logger.error(f"Error fetching {owner}/{repo}: {e}")
        return []


def categorize_issue(title: str, labels: List[Dict] = None) -> str:
    """Categorize an issue based on its title and labels."""
    title_lower = title.lower()

    # Check labels first
    if labels:
        label_names = [l.get("name", "").lower() for l in labels]
        if "bug" in label_names or "kind/bug" in label_names:
            return "bug"
        if "feature" in label_names or "kind/feature" in label_names:
            return "feature"
        if "enhancement" in label_names or "kind/enhancement" in label_names:
            return "enhancement"
        if "documentation" in label_names or "kind/documentation" in label_names:
            return "docs"
        if "refactor" in label_names:
            return "refactor"
        if "chore" in label_names or "kind/chore" in label_names:
            return "chore"

    # Fall back to title patterns
    if any(
        x in title_lower
        for x in ["fix:", "fixes", "bug", "issue", "error", "crash", "broken", "fail"]
    ):
        return "bug"
    if any(
        x in title_lower
        for x in ["feat:", "feature", "add ", "implement", "support ", "new "]
    ):
        return "feature"
    if any(
        x in title_lower
        for x in ["refactor", "rewrite", "cleanup", "improve", "optimize"]
    ):
        return "refactor"
    if any(x in title_lower for x in ["docs:", "documentation", "readme", "comment"]):
        return "docs"
    if any(x in title_lower for x in ["test:", "test", "coverage"]):
        return "test"
    if any(x in title_lower for x in ["chore:", "dependency", "bump", "version"]):
        return "chore"

    return "other"


def extract_pattern(title: str, category: str) -> str:
    """Extract the pattern from a title, replacing specific terms with placeholders."""
    # Common components to replace
    components = [
        "api",
        "backend",
        "frontend",
        "server",
        "client",
        "database",
        "cache",
        "auth",
        "authentication",
        "authorization",
        "login",
        "signup",
        "ui",
        "ux",
        "design",
        "component",
        "page",
        "route",
        "endpoint",
        "memory",
        "cpu",
        "performance",
        "speed",
        "latency",
        "user",
        "admin",
        "admin",
        "account",
        "profile",
        "notification",
        "email",
        "push",
        "sms",
        "payment",
        "billing",
        "subscription",
        "pricing",
        "search",
        "filter",
        "sort",
        "pagination",
        "export",
        "import",
        "upload",
        "download",
        "config",
        "setting",
        "option",
        "preference",
        "error",
        "exception",
        "warning",
        "log",
        "test",
        "mock",
        "stub",
        "fixture",
    ]

    # Action words to keep (they're meaningful patterns)
    action_words = [
        "add",
        "remove",
        "update",
        "delete",
        "create",
        "fix",
        "implement",
        "support",
        "enable",
        "disable",
        "improve",
        "optimize",
        "refactor",
        "cleanup",
        "refactor",
        "migrate",
        "upgrade",
        "downgrade",
        "handle",
        "process",
        "validate",
        "sanitize",
        "escape",
        "include",
        "exclude",
        "filter",
        "sort",
        "search",
        "show",
        "hide",
        "display",
        "render",
        "draw",
        "connect",
        "disconnect",
        "send",
        "receive",
        "fetch",
        "calculate",
        "compute",
        "determine",
        "check",
        "verify",
    ]

    result = title.strip()

    # Remove common prefixes
    prefixes = [
        "[",
        "]",
        "feat:",
        "fix:",
        "refactor:",
        "docs:",
        "test:",
        "chore:",
        "wip:",
    ]
    for prefix in prefixes:
        if result.lower().startswith(prefix.lower()):
            result = result[len(prefix) :].strip()

    # Replace specific terms with placeholders
    placeholders = {
        r"\b(error|exception|issue|bug|problem)\b": "{issue}",
        r"\b(memory|cpu|performance|speed|latency)\b": "{resource}",
        r"\b(user|admin|customer|client)\b": "{user}",
        r"\b(api|backend|server|service)\b": "{component}",
        r"\b(frontend|ui|ux|web|mobile)\b": "{frontend}",
        r"\b(database|db|sql|query)\b": "{database}",
        r"\b(auth|login|signup|password)\b": "{auth}",
        r"\b(file|path|directory|folder)\b": "{path}",
        r"\b(request|response|header|body)\b": "{http}",
        r"\b(test|spec|fixture|mock)\b": "{test}",
        r"\b(config|setting|option|flag)\b": "{config}",
        r"\b(version|release|deploy|build)\b": "{release}",
        r"\b(feature|capability|functionality)\b": "{feature}",
        r"\b(documentation|docs|readme|comment)\b": "{docs}",
        r"\b(error|warning|info|debug)\b": "{log_level}",
        r"\b(enabled?|disabled?)\b": "{state}",
    }

    for pattern, replacement in placeholders.items():
        result = re.sub(pattern, replacement, result, flags=re.IGNORECASE)

    # Clean up extra whitespace
    result = re.sub(r"\s+", " ", result).strip(" -_")

    return result if result else title


def analyze_repos(
    repos: List[Dict], issues_per_repo: int = 100
) -> Dict[str, List[str]]:
    """Analyze multiple repositories and extract patterns."""
    patterns = {
        "bug": [],
        "feature": [],
        "enhancement": [],
        "refactor": [],
        "docs": [],
        "test": [],
        "chore": [],
        "other": [],
    }

    total_repos = len(repos)
    for i, repo_info in enumerate(repos):
        owner = repo_info["owner"]
        repo = repo_info["repo"]

        logger.info(f"[{i + 1}/{total_repos}] Scraping {owner}/{repo}...")

        issues = get_repo_issues(owner, repo, issues_per_repo)

        for issue in issues:
            if "pull_request" in issue:  # Skip PRs
                continue

            title = issue.get("title", "")
            if not title:
                continue

            category = categorize_issue(title, issue.get("labels", []))
            pattern = extract_pattern(title, category)

            if pattern and len(pattern) > 5 and len(pattern) < 100:
                patterns[category].append(pattern)

        # Rate limiting - be nice to GitHub
        time.sleep(1.5)

    return patterns


def deduplicate_patterns(patterns: Dict[str, List[str]]) -> Dict[str, List[str]]:
    """Remove duplicate patterns."""
    for category in patterns:
        seen = set()
        unique = []
        for pattern in patterns[category]:
            # Normalize for comparison
            normalized = pattern.lower().strip()
            if normalized not in seen and len(normalized) > 5:
                seen.add(normalized)
                unique.append(pattern)
        patterns[category] = unique
    return patterns


def count_patterns(patterns: Dict[str, List[str]]) -> Dict[str, int]:
    """Count patterns per category."""
    return {cat: len(pats) for cat, pats in patterns.items()}


def generate_scraper_code(patterns: Dict[str, List[str]]) -> str:
    """Generate Python code from extracted patterns."""
    code = '''"""
GitHub issue patterns - extracted from real repositories.
This file is auto-generated by run_github_scraper.py

Total patterns extracted: {total}
"""

# Patterns by category (extracted from {repo_count} repositories)
GITHUB_ISSUE_PATTERNS = {{
    "bug_patterns": {bug},
    "feature_patterns": {feature},
    "enhancement_patterns": {enhancement},
    "refactor_patterns": {refactor},
    "docs_patterns": {docs},
    "test_patterns": {test},
    "chore_patterns": {chore},
}}

# Components found in B2B SaaS codebases
COMPONENTS = [
    "API", "Authentication", "Authorization", "Dashboard", "Database",
    "Cache", "Queue", "Worker", "Scheduler", "Webhook", "Email Service",
    "Notification Service", "Search", "Analytics", "Billing", "Payment",
    "User Service", "Team Service", "Project Service", "Task Service",
    "File Storage", "CDN", "Rate Limiter", "Load Balancer", "Logger",
    "Metrics", "Health Check", "Config Service", "Feature Flags",
]
'''.format(
        total=sum(len(p) for p in patterns.values()),
        repo_count=len(REPOS_TO_SCRAPE),
        bug=json.dumps(patterns.get("bug", [])[:30], indent=8),
        feature=json.dumps(patterns.get("feature", [])[:30], indent=8),
        enhancement=json.dumps(patterns.get("enhancement", [])[:20], indent=8),
        refactor=json.dumps(patterns.get("refactor", [])[:20], indent=8),
        docs=json.dumps(patterns.get("docs", [])[:15], indent=8),
        test=json.dumps(patterns.get("test", [])[:15], indent=8),
        chore=json.dumps(patterns.get("chore", [])[:15], indent=8),
    )

    return code


def main():
    parser = argparse.ArgumentParser(description="Scrape GitHub for issue patterns")
    parser.add_argument(
        "--repos", type=int, default=50, help="Number of repos to scrape"
    )
    parser.add_argument("--issues", type=int, default=100, help="Issues per repo")
    parser.add_argument(
        "--output", type=str, default="extracted_patterns.json", help="Output file"
    )
    args = parser.parse_args()

    # Use subset of repos
    repos_to_use = REPOS_TO_SCRAPE[: args.repos]

    logger.info(f"Starting GitHub scraper...")
    logger.info(f"Scraping {len(repos_to_use)} repos, {args.issues} issues each...")

    # Analyze repos
    patterns = analyze_repos(repos_to_use, args.issues)

    # Deduplicate
    patterns = deduplicate_patterns(patterns)

    # Count
    counts = count_patterns(patterns)
    logger.info(f"\nPatterns extracted:")
    for cat, count in sorted(counts.items(), key=lambda x: -x[1]):
        logger.info(f"  {cat}: {count}")

    # Save raw patterns
    with open(args.output, "w") as f:
        json.dump(patterns, f, indent=2)
    logger.info(f"Saved patterns to {args.output}")

    # Generate code
    code = generate_scraper_code(patterns)
    code_file = args.output.replace(".json", ".py")
    with open(code_file, "w") as f:
        f.write(code)
    logger.info(f"Generated code to {code_file}")


if __name__ == "__main__":
    main()
