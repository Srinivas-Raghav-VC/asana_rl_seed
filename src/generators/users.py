"""
User generator for Asana seed data.
Generates realistic user data with proper demographic distributions.
Uses US Census Bureau and SSA data for realistic name distributions.
"""

import random
from typing import List, Dict
from datetime import datetime, timedelta

from src.config import DEFAULT_CONFIG, GenerationConfig
from src.utils import generate_uuid, generate_email, random_date, weighted_choice
from src.scrapers.census_scraper import CensusScraper


class UserGenerator:
    """Generates realistic user data for B2B SaaS company.

    Uses CensusScraper for frequency-weighted name generation based on:
    - US Census Bureau surname data (2010)
    - SSA Baby Names database
    """

    # Fallback lists (kept for backwards compatibility, but census is preferred)
    FIRST_NAMES = [
        # Common first names (weighted by frequency)
        "James",
        "Mary",
        "Robert",
        "Patricia",
        "John",
        "Jennifer",
        "Michael",
        "Linda",
        "David",
        "Elizabeth",
        "William",
        "Barbara",
        "Richard",
        "Susan",
        "Joseph",
        "Jessica",
        "Thomas",
        "Sarah",
        "Charles",
        "Karen",
        "Christopher",
        "Lisa",
        "Daniel",
        "Nancy",
        "Matthew",
        "Betty",
        "Anthony",
        "Margaret",
        "Mark",
        "Sandra",
        "Donald",
        "Ashley",
        "Steven",
        "Kimberly",
        "Paul",
        "Emily",
        "Andrew",
        "Donna",
        "Joshua",
        "Michelle",
        "Kenneth",
        "Dorothy",
        "Kevin",
        "Carol",
        "Brian",
        "Amanda",
        "George",
        "Melissa",
        "Timothy",
        "Deborah",
        "Ronald",
        "Stephanie",
        "Edward",
        "Rebecca",
        "Jason",
        "Sharon",
        "Jeffrey",
        "Laura",
        "Ryan",
        "Cynthia",
        "Jacob",
        "Kathleen",
        "Gary",
        "Amy",
        "Nicholas",
        "Angela",
        "Eric",
        "Shirley",
        "Jonathan",
        "Anna",
        "Stephen",
        "Brenda",
        "Larry",
        "Pamela",
        "Justin",
        "Nicole",
        "Scott",
        "Emma",
        "Brandon",
        "Samantha",
        "Benjamin",
        "Katherine",
        "Samuel",
        "Christine",
        "Gregory",
        "Debra",
        "Alexander",
        "Rachel",
        "Frank",
        "Catherine",
        "Patrick",
        "Carolyn",
        "Raymond",
        "Janet",
        "Jack",
        "Ruth",
        "Dennis",
        "Maria",
        "Jerry",
        "Heather",
        "Tyler",
        "Diane",
        "Aaron",
        "Virginia",
        "Jose",
        "Julie",
        "Adam",
        "Olivia",
        "Nathan",
        "Frances",
        "Henry",
        "Joan",
        "Douglas",
        "Evelyn",
        "Zachary",
        "Joyce",
        "Peter",
        "Victoria",
        "Kyle",
        "Kelly",
        "Noah",
        "Christina",
        "Ethan",
        "Lauren",
        "Jeremy",
        "Joann",
        "Walter",
        "Alice",
        "Christian",
        "Christie",
        "Keith",
        "Terry",
        "Roger",
        "Aimee",
        "Terry",
        "Jenna",
        "Austin",
        "Whitney",
        "Sean",
        "Beth",
        "Gerald",
        "Brooke",
        "Carl",
        "Natasha",
        "Harold",
        "Kathryn",
        "Dylan",
        "Erica",
        "Arthur",
        "Judy",
        "Lawrence",
        "Grace",
        "Jordan",
        "Jesse",
        "Jesse",
        "Bonnie",
        "Albert",
        "Julia",
        "Willie",
        "Amanda",
        "Bruce",
        "Rebecca",
        "Gabriel",
        "Virginia",
        "Joe",
        "Stacey",
        "Logan",
        "Alison",
        "Albert",
        "Sylvia",
        "Noah",
        "Nancy",
        "Larry",
        "Michelle",
        "Mario",
        "Teresa",
        "Howard",
        "Ann",
        "Ray",
        "Sara",
        "Philip",
        "Martha",
        "Louis",
        "Jacqueline",
        "Russell",
        "Gloria",
        "Vincent",
        "Tara",
    ]

    LAST_NAMES = [
        "Smith",
        "Johnson",
        "Williams",
        "Brown",
        "Jones",
        "Garcia",
        "Miller",
        "Davis",
        "Rodriguez",
        "Martinez",
        "Hernandez",
        "Lopez",
        "Gonzalez",
        "Wilson",
        "Anderson",
        "Thomas",
        "Taylor",
        "Moore",
        "Jackson",
        "Martin",
        "Lee",
        "Perez",
        "Thompson",
        "White",
        "Harris",
        "Sanchez",
        "Clark",
        "Ramirez",
        "Lewis",
        "Robinson",
        "Walker",
        "Young",
        "Allen",
        "King",
        "Wright",
        "Scott",
        "Torres",
        "Nguyen",
        "Hill",
        "Flores",
        "Green",
        "Adams",
        "Nelson",
        "Baker",
        "Hall",
        "Rivera",
        "Campbell",
        "Mitchell",
        "Carter",
        "Roberts",
        "Turner",
        "Phillips",
        "Evans",
        "Parker",
        "Edwards",
        "Collins",
        "Stewart",
        "Morris",
        "Morales",
        "Murphy",
        "Cook",
        "Rogers",
        "Gutierrez",
        "Ortiz",
        "Morgan",
        "Cooper",
        "Peterson",
        "Bailey",
        "Reed",
        "Kelly",
        "Howard",
        "Ramos",
        "Kim",
        "Cox",
        "Ward",
        "Richardson",
        "Watson",
        "Brooks",
        "Chavez",
        "Wood",
        "James",
        "Bennett",
        "Gray",
        "Mendoza",
        "Ruiz",
        "Hughes",
        "Price",
        "Alvarez",
        "Castillo",
        "Sanders",
        "Patel",
        "Myers",
        "Long",
        "Ross",
        "Foster",
        "Jimenez",
        "Powell",
        "Jenkins",
        "Perry",
        "Russell",
        "Sullivan",
        "Bell",
        "Coleman",
        "Butler",
        "Henderson",
        "Barnes",
        "Gonzales",
        "Fisher",
        "Vasquez",
        "Simmons",
        "Romero",
        "Jordan",
        "Patterson",
        "Alexander",
        "Hamilton",
        "Graham",
        "Reynolds",
        "Griffin",
        "Wallace",
        "Moreno",
        "West",
        "Cole",
        "Hayes",
        "Bryant",
        "Herrera",
        "Gibson",
        "Ellis",
        "Stevens",
        "Murray",
        "Brooks",
        "Carlson",
        "Diaz",
        "Cruz",
        "Eddie",
        "Jordan",
        "Matthews",
        "Kelley",
        "Franklin",
        "Larson",
        "Santiago",
        "Maldonado",
        "Morrison",
        "Franklin",
        "Carlson",
        "Dominguez",
        "Carr",
        "Lawson",
        "Jacobs",
        "Obrien",
        "Lynch",
        "Singh",
        "Vega",
        "Bishop",
        "Montgomery",
        "Oliver",
        "Jensen",
        "Harvey",
        "Williamson",
        "Gilbert",
        "Dean",
        "Sims",
        "Espinoza",
        "Howell",
        "Li",
        "Wong",
        "Reid",
        "Hanson",
        "Le",
        "Mccoy",
        "Garrett",
        "Burton",
    ]

    JOB_TITLES = {
        "engineering": [
            "Software Engineer",
            "Senior Software Engineer",
            "Staff Engineer",
            "Principal Engineer",
            "Engineering Manager",
            "Director of Engineering",
            "VP of Engineering",
            "CTO",
            "DevOps Engineer",
            "QA Engineer",
            "Frontend Engineer",
            "Backend Engineer",
            "Full Stack Engineer",
            "Security Engineer",
            "Data Engineer",
            "ML Engineer",
            "Site Reliability Engineer",
            "Software Developer",
            "Lead Engineer",
            "Distinguished Engineer",
        ],
        "product": [
            "Product Manager",
            "Senior Product Manager",
            "Director of Product",
            "VP of Product",
            "Chief Product Officer",
            "Associate Product Manager",
            "Product Owner",
            "Product Lead",
            "Principal PM",
        ],
        "design": [
            "Product Designer",
            "Senior Designer",
            "UX Designer",
            "UI Designer",
            "Design Manager",
            "Design Lead",
            "Principal Designer",
            "Creative Director",
            "Visual Designer",
            "Interaction Designer",
        ],
        "marketing": [
            "Marketing Manager",
            "Senior Marketing Manager",
            "Director of Marketing",
            "VP of Marketing",
            "CMO",
            "Content Marketing Manager",
            "SEO Specialist",
            "Growth Marketing Manager",
            "Brand Manager",
            "Product Marketing Manager",
            "Marketing Coordinator",
            "Demand Generation Manager",
            "Field Marketing Manager",
        ],
        "sales": [
            "Sales Representative",
            "Account Executive",
            "Senior AE",
            "Sales Manager",
            "Director of Sales",
            "VP of Sales",
            "CRO",
            "SDR",
            "BDR",
            "Sales Operations Manager",
            "Sales Enablement Manager",
            "Enterprise Sales",
            "Revenue Operations",
            "Customer Success Manager",
            "Account Manager",
        ],
        "customer_success": [
            "Customer Success Manager",
            "Senior CSM",
            "Director of Customer Success",
            "VP of Customer Success",
            "Support Engineer",
            "Technical Support Specialist",
            "Implementation Manager",
            "Onboarding Specialist",
            "Solutions Engineer",
        ],
        "operations": [
            "Operations Manager",
            "Senior Operations Manager",
            "Director of Operations",
            "VP of Operations",
            "COO",
            "Business Operations Manager",
            "Office Manager",
            "Facilities Manager",
            "Executive Assistant",
        ],
        "hr": [
            "HR Manager",
            "Senior HR Manager",
            "Director of HR",
            "VP of People",
            "CHRO",
            "HR Business Partner",
            "Recruiter",
            "Senior Recruiter",
            "Talent Acquisition Manager",
            "People Operations",
            "HR Coordinator",
            "Benefits Administrator",
            "Learning & Development Manager",
        ],
        "finance": [
            "Financial Analyst",
            "Senior Financial Analyst",
            "Controller",
            "Director of Finance",
            "VP of Finance",
            "CFO",
            "Accountant",
            "Senior Accountant",
            "Finance Manager",
            "Revenue Analyst",
            "Billing Specialist",
            "Accounts Payable",
            "Accounts Receivable",
        ],
        "legal": [
            "Legal Counsel",
            "Senior Counsel",
            "General Counsel",
            "Chief Legal Officer",
            "Paralegal",
            "Legal Operations",
            "Compliance Manager",
            "Privacy Counsel",
        ],
        "it": [
            "IT Manager",
            "Senior IT Manager",
            "Director of IT",
            "VP of IT",
            "CIO",
            "System Administrator",
            "Network Administrator",
            "Help Desk Specialist",
            "IT Support",
            "Security Analyst",
            "IT Business Analyst",
        ],
        "executive": [
            "CEO",
            "CFO",
            "COO",
            "CTO",
            "CMO",
            "CHRO",
            "General Counsel",
            "President",
            "Chairman",
            "Founder",
            "Co-Founder",
        ],
    }

    TIMEZONES = [
        "America/Los_Angeles",
        "America/Denver",
        "America/Chicago",
        "America/New_York",
        "America/Toronto",
        "Europe/London",
        "Europe/Paris",
        "Europe/Berlin",
        "Asia/Tokyo",
        "Asia/Singapore",
        "Asia/Dubai",
        "Australia/Sydney",
    ]

    def __init__(self, config: GenerationConfig = DEFAULT_CONFIG):
        self.config = config
        # Use the census scraper for weighted name generation
        self.census = CensusScraper()
        self.users: List[Dict] = []
        self._used_emails: set = set()

    def generate(self, organization_id: str, email_domain: str) -> List[Dict]:
        """Generate all users for the organization."""
        self.users = []
        self._used_emails = set()
        num_employees = self.config.num_employees

        # Calculate employees per department
        dept_counts = {}
        for dept, pct in self.config.department_distribution.items():
            dept_counts[dept] = int(num_employees * pct)

        # Add remaining to largest department
        total_assigned = sum(dept_counts.values())
        if total_assigned < num_employees:
            # Find department with most employees
            largest_dept = "engineering"
            max_count = 0
            for dept, count in dept_counts.items():
                if count > max_count:
                    max_count = count
                    largest_dept = dept
            dept_counts[largest_dept] += num_employees - total_assigned

        # Generate users for each department
        for dept, count in dept_counts.items():
            self._generate_department_users(dept, count, organization_id, email_domain)

        return self.users

    def _generate_department_users(
        self, department: str, count: int, organization_id: str, email_domain: str
    ) -> None:
        """Generate users for a specific department."""
        job_titles = self.JOB_TITLES.get(department, ["Employee"])

        for _ in range(count):
            # Use Census-weighted name generation for realistic demographics
            first_name = self.census.get_first_name()
            last_name = self.census.get_surname()

            # Determine seniority based on distribution
            seniority = self._get_seniority_for_dept(department)

            # Select job title
            job_title = random.choice(job_titles)
            if seniority in ["manager", "director", "vp", "c_level"]:
                job_title = self._get_title_for_seniority(job_titles, seniority)

            # Generate unique email with better collision handling
            email = None
            suffix = 0
            for _ in range(20):  # More attempts
                if suffix == 0:
                    email = generate_email(first_name, last_name, email_domain)
                else:
                    email = f"{first_name.lower()}.{last_name.lower()}{suffix}@{email_domain}"

                if email not in self._used_emails:
                    self._used_emails.add(email)
                    break
                suffix += 1

            # Final fallback with UUID to guarantee uniqueness
            if email is None or email in self._used_emails:
                email = f"{first_name.lower()}.{last_name.lower()}.{generate_uuid()[:8]}@{email_domain}"
                self._used_emails.add(email)

            user = {
                "user_id": generate_uuid(),
                "organization_id": organization_id,
                "email": email,
                "first_name": first_name,
                "last_name": last_name,
                "job_title": job_title,
                "department": department,
                "seniority_level": seniority,
                "profile_photo_url": None,
                "is_active": True,
                "timezone": self._get_timezone(department),
                "created_at": self._get_random_created_at().isoformat(),
                "updated_at": datetime.now().isoformat(),
                "last_active_at": self._get_random_last_active().isoformat(),
            }
            self.users.append(user)

    def _get_seniority_for_dept(self, department: str) -> str:
        """Get seniority level based on department distribution."""
        # Executive roles only in certain departments
        if department == "executive":
            return weighted_choice(
                ["c_level", "vp", "director", "manager"], [0.3, 0.3, 0.25, 0.15]
            )

        # Use general seniority distribution
        return weighted_choice(
            list(self.config.seniority_distribution.keys()),
            list(self.config.seniority_distribution.values()),
        )

    def _get_title_for_seniority(self, titles: List[str], seniority: str) -> str:
        """Select appropriate job title for seniority level."""
        if seniority == "c_level":
            c_level_titles = [
                t
                for t in titles
                if any(
                    x in t.lower()
                    for x in [
                        "ceo",
                        "cfo",
                        "cto",
                        "cmo",
                        "chro",
                        "coo",
                        "chief",
                        "founder",
                    ]
                )
            ]
            return (
                random.choice(c_level_titles) if c_level_titles else "C-Level Executive"
            )
        elif seniority == "vp":
            vp_titles = [
                t for t in titles if "vp" in t.lower() or "vice president" in t.lower()
            ]
            return random.choice(vp_titles) if vp_titles else "Vice President"
        elif seniority == "director":
            director_titles = [t for t in titles if "director" in t.lower()]
            return random.choice(director_titles) if director_titles else "Director"
        elif seniority == "manager":
            manager_titles = [t for t in titles if "manager" in t.lower()]
            return random.choice(manager_titles) if manager_titles else "Manager"

        return random.choice(titles)

    def _get_timezone(self, department: str) -> str:
        """Get timezone based on department (remote work distribution)."""
        weights = [
            0.35,
            0.15,
            0.2,
            0.2,
            0.05,
            0.02,
            0.01,
            0.01,
            0.005,
            0.005,
            0.002,
            0.003,
        ]
        return weighted_choice(self.TIMEZONES, weights)

    def _get_random_created_at(self) -> datetime:
        """Generate random account creation date (company history)."""
        # Most employees hired in last 2 years
        days_back = random.randint(1, 730)
        return datetime.now() - timedelta(days=days_back)

    def _get_random_last_active(self) -> datetime:
        """Generate random last active timestamp."""
        # Most users active in last 7 days
        days_back = random.randint(0, 14)
        return datetime.now() - timedelta(days=days_back, hours=random.randint(0, 23))

    def get_users_by_department(self, department: str) -> List[Dict]:
        """Get all users in a specific department."""
        return [u for u in self.users if u["department"] == department]

    def get_users_by_team(self, team_id: str) -> List[Dict]:
        """Get all users in a specific team."""
        # This will be filtered later based on team memberships
        return self.users


class TeamGenerator:
    """Generates realistic team data for B2B SaaS company."""

    TEAM_NAMES = {
        "engineering": [
            "Platform Engineering",
            "Backend Platform",
            "Frontend Platform",
            "Core Infrastructure",
            "SRE",
            "DevOps",
            "Data Platform",
            "ML Platform",
            "Security Engineering",
            "Quality Engineering",
            "Mobile Engineering",
            "Web Engineering",
            "API Platform",
            "Search Engineering",
            "Payments Engineering",
            "Identity Team",
            "Growth Engineering",
            "Product Engineering",
            "Core Product",
            "Feature Engineering",
            "Performance Team",
            "Release Engineering",
        ],
        "product": [
            "Core Product",
            "Growth Product",
            "Enterprise Product",
            "Mobile Product",
            "Integration Product",
            "Analytics Product",
            "User Research",
            "Product Design",
            "Product Operations",
        ],
        "design": [
            "Product Design",
            "UX Research",
            "Visual Design",
            "Design Systems",
            "Brand Design",
            "Content Design",
        ],
        "marketing": [
            "Demand Generation",
            "Content Marketing",
            "Brand Marketing",
            "Product Marketing",
            "Field Marketing",
            "Digital Marketing",
            "Growth Marketing",
            "Lifecycle Marketing",
            "Marketing Operations",
        ],
        "sales": [
            "Enterprise Sales",
            "Mid-Market Sales",
            "SMB Sales",
            "Sales Development",
            "Sales Enablement",
            "Account Management",
            "Customer Success",
            "Revenue Operations",
            "Partnerships",
        ],
        "customer_success": [
            "Technical Support",
            "Customer Success Managers",
            "Implementation",
            "Onboarding",
            "Professional Services",
            "Support Engineering",
        ],
        "operations": [
            "Business Operations",
            "Finance Operations",
            "Legal Operations",
            "People Operations",
            "Office Operations",
            "IT Operations",
        ],
        "hr": [
            "Talent Acquisition",
            "People Partner",
            "Learning & Development",
            "HR Operations",
            "Benefits",
            "Recruiting",
            "D&I",
        ],
        "finance": [
            "Financial Planning",
            "Accounting",
            "Revenue Operations",
            "Procurement",
            "Tax",
            "Treasury",
        ],
        "legal": [
            "Legal",
            "Compliance",
            "Privacy",
            "Contracts",
            "Corporate",
        ],
        "it": [
            "IT Support",
            "IT Infrastructure",
            "Security",
            "Help Desk",
        ],
    }

    def __init__(self, config: GenerationConfig = DEFAULT_CONFIG):
        self.config = config
        self.teams: List[Dict] = []

    def generate(self, organization_id: str) -> List[Dict]:
        """Generate all teams for the organization."""
        self.teams = []
        teams_per_dept = int(self.config.num_teams / len(self.TEAM_NAMES))

        for dept, names in self.TEAM_NAMES.items():
            num_teams = min(len(names), max(2, teams_per_dept))
            selected_names = random.sample(names, min(num_teams, len(names)))

            for name in selected_names:
                team = {
                    "team_id": generate_uuid(),
                    "organization_id": organization_id,
                    "name": name,
                    "description": self._generate_description(dept, name),
                    "team_type": dept,
                    "visibility": self._get_visibility(),
                    "created_at": self._get_random_created_at().isoformat(),
                    "updated_at": datetime.now().isoformat(),
                }
                self.teams.append(team)

        return self.teams

    def _generate_description(self, dept: str, team_name: str) -> str:
        """Generate realistic team description."""
        descriptions = {
            "engineering": f"Building and maintaining the {team_name} systems that power our platform.",
            "product": f"Driving product vision and strategy for {team_name} initiatives.",
            "design": f"Creating beautiful and intuitive experiences for our {team_name} features.",
            "marketing": f"Executing {team_name} strategies to drive growth and brand awareness.",
            "sales": f"Growing our customer base through {team_name} initiatives.",
            "customer_success": f"Ensuring customer success through {team_name} excellence.",
            "operations": f"Supporting business operations for {team_name} functions.",
            "hr": f"Building world-class {team_name} capabilities.",
            "finance": f"Managing {team_name} for the organization.",
            "legal": f"Providing {team_name} guidance and compliance.",
            "it": f"Delivering {team_name} solutions for the company.",
        }
        return descriptions.get(dept, f"Team responsible for {team_name}.")

    def _get_visibility(self) -> str:
        """Get team visibility setting."""
        return weighted_choice(["public", "private", "secret"], [0.7, 0.25, 0.05])

    def _get_random_created_at(self) -> datetime:
        """Generate random team creation date."""
        days_back = random.randint(30, 1095)  # 1 month to 3 years
        return datetime.now() - timedelta(days=days_back)

    def get_teams_by_type(self, team_type: str) -> List[Dict]:
        """Get all teams of a specific type."""
        return [t for t in self.teams if t["team_type"] == team_type]
