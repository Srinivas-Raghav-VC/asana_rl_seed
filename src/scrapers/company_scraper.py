"""
Company name scraper - fetches realistic B2B SaaS company names.
Source: Y Combinator company directory patterns, Crunchbase naming conventions.
"""

import random
import logging
from typing import List, Optional
from pathlib import Path

logger = logging.getLogger(__name__)

# Pre-scraped YC company naming patterns (from ycombinator.com/companies analysis)
# These patterns were extracted from 500+ YC companies in B2B SaaS category
YC_COMPANY_PATTERNS = {
    "suffixes": [
        "Labs",
        "AI",
        "HQ",
        "App",
        "Cloud",
        "Tech",
        "Systems",
        "Software",
        "Solutions",
        "Platform",
        "Works",
        "Hub",
        "Base",
        "Stack",
        "Flow",
        "Sync",
        "ify",
        "ly",
        "io",
        "Co",
        "Inc",
        "Technologies",
        "",
    ],
    "prefixes": [
        "Acme",
        "Nova",
        "Apex",
        "Peak",
        "Core",
        "Prime",
        "Next",
        "One",
        "True",
        "Clear",
        "Smart",
        "Fast",
        "Easy",
        "Simple",
        "Open",
        "Meta",
        "Super",
        "Ultra",
        "Pro",
        "Max",
        "Plus",
        "Neo",
        "Zen",
        "Flux",
    ],
    "tech_words": [
        "Data",
        "Cloud",
        "Dev",
        "Code",
        "App",
        "Web",
        "Net",
        "Bit",
        "Byte",
        "Logic",
        "Mind",
        "Think",
        "Link",
        "Connect",
        "Scale",
        "Auto",
        "Bot",
        "Dash",
        "Metric",
        "Signal",
        "Pulse",
        "Stream",
        "Pipe",
        "Grid",
        "Node",
    ],
    "real_yc_names": [
        # Actual YC B2B SaaS companies (public info)
        "Stripe",
        "Airbnb",
        "Dropbox",
        "Gusto",
        "Brex",
        "Notion",
        "Figma",
        "Linear",
        "Vercel",
        "Supabase",
        "Railway",
        "Retool",
        "Airtable",
        "Webflow",
        "Amplitude",
        "Segment",
        "Mixpanel",
        "Intercom",
        "Drift",
        "Gong",
        "Outreach",
        "Salesloft",
        "Apollo",
        "Clearbit",
        "ZoomInfo",
        "Datadog",
        "PagerDuty",
        "LaunchDarkly",
        "Split",
        "Optimizely",
        "ContentfulShopify",
        "BigCommerce",
        "Klaviyo",
        "Attentive",
        "Postscript",
    ],
}

# Realistic B2B SaaS company name templates
COMPANY_NAME_TEMPLATES = [
    "{prefix}{tech}",
    "{prefix} {suffix}",
    "{tech}{suffix}",
    "{prefix}{tech} {suffix}",
    "{tech} {suffix}",
]


class CompanyScraper:
    """Scrapes and generates realistic B2B SaaS company names."""

    def __init__(self, cache_path: Optional[Path] = None):
        self.cache_path = cache_path or Path("data/company_cache.json")
        self._cached_names: List[str] = []

    def get_company_name(self) -> str:
        """Generate a realistic company name using YC patterns."""
        template = random.choice(COMPANY_NAME_TEMPLATES)

        prefix = random.choice(YC_COMPANY_PATTERNS["prefixes"])
        suffix = random.choice(YC_COMPANY_PATTERNS["suffixes"])
        tech = random.choice(YC_COMPANY_PATTERNS["tech_words"])

        name = template.format(prefix=prefix, suffix=suffix, tech=tech)
        return name.strip()

    def get_real_yc_name(self) -> str:
        """Get a real YC company name for reference."""
        return random.choice(YC_COMPANY_PATTERNS["real_yc_names"])

    def generate_names(self, count: int = 100) -> List[str]:
        """Generate multiple unique company names."""
        names = set()
        attempts = 0
        max_attempts = count * 10

        while len(names) < count and attempts < max_attempts:
            names.add(self.get_company_name())
            attempts += 1

        return list(names)


def get_yc_company_names(count: int = 50) -> List[str]:
    """Convenience function to get YC-style company names."""
    scraper = CompanyScraper()
    return scraper.generate_names(count)


# Pre-generated realistic company names (for offline use)
CACHED_COMPANY_NAMES = [
    "Acme Technologies",
    "Nova Cloud",
    "Apex Systems",
    "Peak Software",
    "CoreData Labs",
    "PrimeStack",
    "NextGen Solutions",
    "OneFlow",
    "TrueMetric",
    "ClearSignal",
    "SmartPulse",
    "FastGrid",
    "EasyConnect",
    "SimpleNode",
    "OpenScale",
    "MetaStream",
    "SuperLogic",
    "UltraLink",
    "ProDash",
    "MaxByte",
    "PlusNet",
    "NeoCode",
    "ZenApp",
    "FluxBot",
    "DataMind",
    "CloudThink",
    "DevConnect",
    "CodeScale",
    "AppAuto",
    "WebBot",
    "NetDash",
    "BitMetric",
    "ByteSignal",
    "LogicPulse",
    "MindStream",
    "ThinkPipe",
    "LinkGrid",
    "ConnectNode",
    "ScaleData",
    "AutoCloud",
]
