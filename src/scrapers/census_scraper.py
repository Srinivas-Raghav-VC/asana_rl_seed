"""
Census name scraper - fetches real US Census Bureau and SSA data.

Sources:
- US Census Bureau Surnames: https://www.census.gov/topics/population/genealogy/data/2010_surnames.html
- SSA Baby Names: https://www.ssa.gov/oact/babynames/

This scraper downloads actual data files and caches them locally for reuse.
"""

import random
import logging
import os
import csv
import zipfile
import io
from pathlib import Path
from typing import List, Tuple, Optional
import urllib.request
import urllib.error

logger = logging.getLogger(__name__)

# Cache directory for downloaded data
CACHE_DIR = Path(__file__).parent.parent.parent / "data" / "cache"

# Official data source URLs
CENSUS_SURNAMES_URL = "https://www2.census.gov/topics/genealogy/2010surnames/names.zip"
SSA_NAMES_URL = "https://www.ssa.gov/oact/babynames/names.zip"

# Fallback data (used if network unavailable)
FALLBACK_SURNAMES = [
    ("Smith", 2442977), ("Johnson", 1932812), ("Williams", 1625252),
    ("Brown", 1437026), ("Jones", 1425470), ("Garcia", 1166120),
    ("Miller", 1161437), ("Davis", 1116357), ("Rodriguez", 1094924),
    ("Martinez", 1060159), ("Hernandez", 1043281), ("Lopez", 874523),
    ("Gonzalez", 841025), ("Wilson", 801882), ("Anderson", 784404),
    ("Thomas", 756142), ("Taylor", 751209), ("Moore", 724374),
    ("Jackson", 708099), ("Martin", 702625), ("Lee", 693023),
    ("Perez", 681645), ("Thompson", 664644), ("White", 660491),
    ("Harris", 624252), ("Sanchez", 612752), ("Clark", 562679),
    ("Ramirez", 557423), ("Lewis", 531781), ("Robinson", 529821),
    ("Walker", 523129), ("Young", 484447), ("Allen", 482607),
    ("King", 465422), ("Wright", 458980), ("Scott", 439530),
    ("Torres", 437813), ("Nguyen", 437645), ("Hill", 434827),
    ("Flores", 433969), ("Green", 430182), ("Adams", 427240),
    ("Nelson", 423439), ("Baker", 419586), ("Hall", 407076),
    ("Rivera", 391306), ("Campbell", 386157), ("Mitchell", 384046),
    ("Carter", 376966), ("Roberts", 376774), ("Patel", 229552),
]

FALLBACK_MALE_NAMES = [
    ("James", 4748138), ("Robert", 4499901), ("John", 4510721),
    ("Michael", 4350824), ("David", 3611329), ("William", 3614424),
    ("Richard", 2563082), ("Joseph", 2603445), ("Thomas", 2304946),
    ("Charles", 2106075), ("Christopher", 2032352), ("Daniel", 2007646),
    ("Matthew", 1600285), ("Anthony", 1403766), ("Mark", 1346509),
    ("Donald", 1348091), ("Steven", 1281069), ("Paul", 1286846),
    ("Andrew", 1272048), ("Joshua", 1266931), ("Kenneth", 1226432),
    ("Kevin", 1173847), ("Brian", 1166724), ("George", 1252203),
    ("Timothy", 1069165), ("Ronald", 1073693), ("Edward", 1095083),
    ("Jason", 999170), ("Jeffrey", 973823), ("Ryan", 978417),
]

FALLBACK_FEMALE_NAMES = [
    ("Mary", 3265105), ("Patricia", 1571609), ("Jennifer", 1467664),
    ("Linda", 1452428), ("Barbara", 1435763), ("Elizabeth", 1436286),
    ("Susan", 1120185), ("Jessica", 1045519), ("Sarah", 1001397),
    ("Karen", 985728), ("Lisa", 965003), ("Nancy", 978824),
    ("Betty", 932080), ("Margaret", 943094), ("Sandra", 873364),
    ("Ashley", 755441), ("Kimberly", 906569), ("Emily", 844644),
    ("Donna", 863104), ("Michelle", 811401), ("Dorothy", 799558),
    ("Carol", 807294), ("Amanda", 771595), ("Melissa", 753260),
    ("Deborah", 739809), ("Stephanie", 743878), ("Rebecca", 737646),
    ("Sharon", 740752), ("Laura", 685352), ("Cynthia", 705685),
]


class CensusScraper:
    """
    Scrapes real US Census Bureau and SSA data for realistic name generation.

    Data is downloaded from official government sources and cached locally.
    Falls back to embedded data if network is unavailable.
    """

    def __init__(self, use_cache: bool = True):
        self.use_cache = use_cache
        self._surnames: Optional[Tuple[List[str], List[float]]] = None
        self._male_names: Optional[Tuple[List[str], List[float]]] = None
        self._female_names: Optional[Tuple[List[str], List[float]]] = None
        self._data_loaded = False

        # Ensure cache directory exists
        CACHE_DIR.mkdir(parents=True, exist_ok=True)

    def _download_file(self, url: str, filename: str) -> Optional[bytes]:
        """Download a file from URL with caching."""
        cache_path = CACHE_DIR / filename

        # Check cache first
        if self.use_cache and cache_path.exists():
            logger.info(f"Loading cached data from {cache_path}")
            return cache_path.read_bytes()

        # Download from URL
        try:
            logger.info(f"Downloading data from {url}...")
            req = urllib.request.Request(
                url,
                headers={'User-Agent': 'Mozilla/5.0 (Research Project)'}
            )
            with urllib.request.urlopen(req, timeout=30) as response:
                data = response.read()

            # Cache the downloaded data
            if self.use_cache:
                cache_path.write_bytes(data)
                logger.info(f"Cached data to {cache_path}")

            return data
        except (urllib.error.URLError, urllib.error.HTTPError) as e:
            logger.warning(f"Failed to download from {url}: {e}")
            return None

    def _load_census_surnames(self) -> List[Tuple[str, int]]:
        """
        Load surnames from US Census Bureau 2010 data.

        Source: https://www.census.gov/topics/population/genealogy/data/2010_surnames.html
        File format: CSV with columns: name, rank, count, prop100k, cum_prop100k, pctwhite, pctblack, etc.
        """
        data = self._download_file(CENSUS_SURNAMES_URL, "census_surnames.zip")

        if data is None:
            logger.warning("Using fallback surname data")
            return FALLBACK_SURNAMES

        try:
            surnames = []
            with zipfile.ZipFile(io.BytesIO(data)) as zf:
                # Find the CSV file in the zip
                csv_files = [f for f in zf.namelist() if f.endswith('.csv')]
                if not csv_files:
                    raise ValueError("No CSV file found in surnames zip")

                with zf.open(csv_files[0]) as f:
                    # Read as text
                    content = io.TextIOWrapper(f, encoding='utf-8')
                    reader = csv.DictReader(content)

                    for row in reader:
                        name = row.get('name', '').strip().title()
                        count_str = row.get('count', '0').replace(',', '')

                        # Skip invalid entries
                        if not name or ' ' in name or len(name) < 2:
                            continue
                        if 'other' in name.lower() or 'all' in name.lower():
                            continue

                        if count_str.isdigit():
                            count = int(count_str)
                            if count > 10000:  # Only include common names
                                surnames.append((name, count))

            logger.info(f"Loaded {len(surnames)} surnames from Census Bureau data")
            return surnames if surnames else FALLBACK_SURNAMES

        except Exception as e:
            logger.warning(f"Error parsing Census data: {e}. Using fallback.")
            return FALLBACK_SURNAMES

    def _load_ssa_names(self) -> Tuple[List[Tuple[str, int]], List[Tuple[str, int]]]:
        """
        Load first names from SSA Baby Names database.

        Source: https://www.ssa.gov/oact/babynames/
        File format: ZIP containing yearly files (yobYYYY.txt) with format: name,gender,count
        """
        data = self._download_file(SSA_NAMES_URL, "ssa_names.zip")

        if data is None:
            logger.warning("Using fallback first name data")
            return FALLBACK_MALE_NAMES, FALLBACK_FEMALE_NAMES

        try:
            male_counts = {}
            female_counts = {}

            with zipfile.ZipFile(io.BytesIO(data)) as zf:
                # Process all yearly files
                for filename in zf.namelist():
                    if filename.startswith('yob') and filename.endswith('.txt'):
                        with zf.open(filename) as f:
                            content = io.TextIOWrapper(f, encoding='utf-8')
                            for line in content:
                                parts = line.strip().split(',')
                                if len(parts) == 3:
                                    name, gender, count = parts
                                    count = int(count)

                                    if gender == 'M':
                                        male_counts[name] = male_counts.get(name, 0) + count
                                    else:
                                        female_counts[name] = female_counts.get(name, 0) + count

            # Convert to sorted lists (top names first)
            male_names = sorted(male_counts.items(), key=lambda x: x[1], reverse=True)[:100]
            female_names = sorted(female_counts.items(), key=lambda x: x[1], reverse=True)[:100]

            logger.info(f"Loaded {len(male_names)} male and {len(female_names)} female names from SSA data")
            return male_names, female_names

        except Exception as e:
            logger.warning(f"Error parsing SSA data: {e}. Using fallback.")
            return FALLBACK_MALE_NAMES, FALLBACK_FEMALE_NAMES

    def _ensure_data_loaded(self):
        """Lazy load data on first use."""
        if self._data_loaded:
            return

        # Load surnames
        surnames_data = self._load_census_surnames()
        self._surnames = self._normalize_weights(surnames_data)

        # Load first names
        male_data, female_data = self._load_ssa_names()
        self._male_names = self._normalize_weights(male_data)
        self._female_names = self._normalize_weights(female_data)

        self._data_loaded = True

    def _normalize_weights(
        self, data: List[Tuple[str, int]]
    ) -> Tuple[List[str], List[float]]:
        """Convert counts to normalized probabilities."""
        names = [item[0] for item in data]
        counts = [item[1] for item in data]
        total = sum(counts)
        weights = [c / total for c in counts]
        return names, weights

    def get_surname(self) -> str:
        """Get a surname weighted by Census frequency."""
        self._ensure_data_loaded()
        names, weights = self._surnames
        return random.choices(names, weights=weights, k=1)[0]

    def get_first_name(self, gender: str = "random") -> str:
        """Get a first name weighted by SSA frequency."""
        self._ensure_data_loaded()

        if gender == "random":
            gender = random.choice(["male", "female"])

        if gender == "male":
            names, weights = self._male_names
        else:
            names, weights = self._female_names

        return random.choices(names, weights=weights, k=1)[0]

    def get_full_name(self, gender: str = "random") -> Tuple[str, str]:
        """Get a full name (first, last) tuple."""
        return self.get_first_name(gender), self.get_surname()

    def generate_names(self, count: int = 100) -> List[Tuple[str, str]]:
        """Generate multiple unique full names."""
        names = set()
        attempts = 0
        max_attempts = count * 5

        while len(names) < count and attempts < max_attempts:
            names.add(self.get_full_name())
            attempts += 1

        return list(names)

    def get_data_sources(self) -> dict:
        """Return information about data sources used."""
        return {
            "surnames": {
                "source": "US Census Bureau 2010 Surnames",
                "url": CENSUS_SURNAMES_URL,
                "citation": "US Census Bureau. (2016). Frequently Occurring Surnames from the 2010 Census."
            },
            "first_names": {
                "source": "Social Security Administration Baby Names",
                "url": SSA_NAMES_URL,
                "citation": "Social Security Administration. (2023). Beyond the Top 1000 Names."
            }
        }


def get_census_names(count: int = 100) -> List[Tuple[str, str]]:
    """Convenience function to get Census-weighted names."""
    scraper = CensusScraper()
    return scraper.generate_names(count)
