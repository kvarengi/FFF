"""
GitHub Kvarengi Validator - Валидатор контрибуторов GitHub kvarengi
Advanced GitHub API integration for robot agent verification

Features:
- Real-time GitHub API integration
- Kvarengi organization membership verification
- Commit history analysis
- Repository contribution tracking
- Automated scoring system
"""

import asyncio
import logging
import aiohttp
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import os

logger = logging.getLogger("GitHubValidator")

class ContributionType(Enum):
    """Types of GitHub contributions"""
    COMMITS = "commits"
    PULL_REQUESTS = "pull_requests"
    ISSUES = "issues"
    CODE_REVIEWS = "code_reviews"
    RELEASES = "releases"
    WIKI_EDITS = "wiki_edits"

class RepositoryCategory(Enum):
    """Repository categories for scoring"""
    AI_CORE = "ai_core"              # Core AI/ML repositories
    BLOCKCHAIN = "blockchain"        # Blockchain/DeFi projects  
    FERTILITY_TECH = "fertility_tech" # Fertility technology
    INFRASTRUCTURE = "infrastructure" # DevOps/Infrastructure
    RESEARCH = "research"            # Research papers/studies
    TOOLS = "tools"                  # Developer tools
    EXPERIMENTAL = "experimental"    # Experimental projects

@dataclass
class GitHubContribution:
    """Individual GitHub contribution record"""
    contribution_id: str
    contributor: str
    repository: str
    contribution_type: ContributionType
    
    # Contribution details
    commit_hash: Optional[str]
    pull_request_number: Optional[int]
    issue_number: Optional[int]
    
    # Metrics
    lines_added: int
    lines_deleted: int
    files_changed: int
    
    # Timestamps
    created_date: datetime
    merged_date: Optional[datetime]
    
    # Quality metrics
    code_quality_score: float
    innovation_level: float
    complexity_score: float

@dataclass
class RepositoryProfile:
    """Repository profile and categorization"""
    repository_name: str
    organization: str
    category: RepositoryCategory
    
    # Repository metrics
    stars: int
    forks: int
    watchers: int
    issues_count: int
    pull_requests_count: int
    
    # Activity metrics
    last_commit: datetime
    commit_frequency: float  # commits per day
    contributor_count: int
    
    # Scoring weights
    importance_weight: float  # 0.1 - 2.0
    difficulty_multiplier: float  # 0.5 - 3.0

@dataclass
class ContributorProfile:
    """Complete contributor profile"""
    github_username: str
    user_id: int
    
    # Basic profile
    name: str
    email: str
    bio: str
    location: str
    company: str
    
    # Account metrics
    account_age_days: int
    public_repos: int
    followers: int
    following: int
    
    # Kvarengi specific
    is_kvarengi_member: bool
    kvarengi_join_date: Optional[datetime]
    kvarengi_role: str  # member, collaborator, owner
    
    # Contribution summary
    total_contributions: int
    contributions_by_type: Dict[ContributionType, int]
    repositories_contributed: List[str]
    contribution_score: float
    
    # Time analysis
    first_contribution: Optional[datetime]
    last_contribution: Optional[datetime]
    active_days: int
    contribution_consistency: float  # 0-1 score

class GitHubKvarengiValidator:
    """Advanced GitHub validator for kvarengi contributors"""
    
    def __init__(self, github_token: Optional[str] = None):
        self.github_token = github_token or os.getenv('GITHUB_TOKEN')
        self.api_base = "https://api.github.com"
        self.kvarengi_org = "kvarengi"
        
        # Rate limiting
        self.rate_limit_remaining = 5000
        self.rate_limit_reset = datetime.now()
        
        # Caching
        self.contributor_cache: Dict[str, ContributorProfile] = {}
        self.repository_cache: Dict[str, RepositoryProfile] = {}
        self.contribution_cache: Dict[str, List[GitHubContribution]] = {}
        
        # Scoring configuration
        self.scoring_weights = {
            ContributionType.COMMITS: 1.0,
            ContributionType.PULL_REQUESTS: 3.0,
            ContributionType.ISSUES: 0.5,
            ContributionType.CODE_REVIEWS: 2.0,
            ContributionType.RELEASES: 5.0,
            ContributionType.WIKI_EDITS: 0.3
        }
        
        self.category_multipliers = {
            RepositoryCategory.AI_CORE: 2.0,
            RepositoryCategory.BLOCKCHAIN: 1.8,
            RepositoryCategory.FERTILITY_TECH: 2.5,
            RepositoryCategory.INFRASTRUCTURE: 1.2,
            RepositoryCategory.RESEARCH: 1.5,
            RepositoryCategory.TOOLS: 1.0,
            RepositoryCategory.EXPERIMENTAL: 0.8
        }
        
    async def initialize(self):
        """Initialize GitHub validator"""
        logger.info("🐙 Initializing GitHub Kvarengi Validator...")
        
        # Verify GitHub token
        if not self.github_token:
            logger.warning("⚠️ No GitHub token provided - using anonymous access (limited)")
        else:
            await self._verify_github_token()
            
        # Load kvarengi organization data
        await self._load_kvarengi_organization()
        
        # Setup repository categorization
        await self._setup_repository_categories()
        
        logger.info("✅ GitHub Validator ready for contributor verification")
        
    async def _verify_github_token(self):
        """Verify GitHub token validity"""
        
        headers = {
            'Authorization': f'token {self.github_token}',
            'Accept': 'application/vnd.github.v3+json'
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.api_base}/user", headers=headers) as response:
                    if response.status == 200:
                        user_data = await response.json()
                        logger.info(f"✅ GitHub token verified: {user_data.get('login')}")
                        
                        # Check rate limits
                        self.rate_limit_remaining = int(response.headers.get('X-RateLimit-Remaining', 5000))
                        reset_timestamp = int(response.headers.get('X-RateLimit-Reset', 0))
                        self.rate_limit_reset = datetime.fromtimestamp(reset_timestamp)
                        
                        logger.info(f"📊 Rate limit: {self.rate_limit_remaining} requests remaining")
                    else:
                        logger.error(f"❌ Invalid GitHub token: {response.status}")
                        
        except Exception as e:
            logger.error(f"GitHub token verification failed: {e}")
            
    async def _load_kvarengi_organization(self):
        """Load kvarengi organization data"""
        
        headers = self._get_headers()
        
        try:
            async with aiohttp.ClientSession() as session:
                # Get organization info
                async with session.get(f"{self.api_base}/orgs/{self.kvarengi_org}", headers=headers) as response:
                    if response.status == 200:
                        org_data = await response.json()
                        logger.info(f"🏢 Kvarengi org loaded:")
                        logger.info(f"   Name: {org_data.get('name', 'kvarengi')}")
                        logger.info(f"   Public repos: {org_data.get('public_repos', 0)}")
                        logger.info(f"   Created: {org_data.get('created_at', 'unknown')}")
                    else:
                        logger.warning(f"⚠️ Could not load kvarengi org: {response.status}")
                        
        except Exception as e:
            logger.error(f"Failed to load kvarengi organization: {e}")
            
    async def _setup_repository_categories(self):
        """Setup repository categorization rules"""
        
        # Repository patterns for auto-categorization
        self.repo_patterns = {
            RepositoryCategory.AI_CORE: [
                r".*ai.*", r".*neural.*", r".*machine.*learning.*", 
                r".*deep.*learning.*", r".*transformer.*", r".*llm.*"
            ],
            RepositoryCategory.BLOCKCHAIN: [
                r".*blockchain.*", r".*crypto.*", r".*defi.*", 
                r".*token.*", r".*smart.*contract.*", r".*web3.*"
            ],
            RepositoryCategory.FERTILITY_TECH: [
                r".*fertility.*", r".*reproduction.*", r".*embryo.*",
                r".*ivf.*", r".*pregnancy.*", r".*conception.*"
            ],
            RepositoryCategory.INFRASTRUCTURE: [
                r".*infra.*", r".*devops.*", r".*docker.*",
                r".*kubernetes.*", r".*deploy.*", r".*ci.*cd.*"
            ],
            RepositoryCategory.RESEARCH: [
                r".*research.*", r".*paper.*", r".*study.*",
                r".*experiment.*", r".*analysis.*", r".*data.*"
            ],
            RepositoryCategory.TOOLS: [
                r".*tool.*", r".*util.*", r".*cli.*",
                r".*sdk.*", r".*api.*", r".*library.*"
            ]
        }
        
        logger.info(f"📁 Repository categorization rules configured")
        
    def _get_headers(self) -> Dict[str, str]:
        """Get GitHub API headers"""
        
        headers = {
            'Accept': 'application/vnd.github.v3+json',
            'User-Agent': 'FFF-Robot-Agent-Validator/1.0'
        }
        
        if self.github_token:
            headers['Authorization'] = f'token {self.github_token}'
            
        return headers
        
    async def verify_kvarengi_contributor(self, github_username: str) -> ContributorProfile:
        """Verify and analyze kvarengi contributor"""
        
        # Check cache first
        if github_username in self.contributor_cache:
            cached_profile = self.contributor_cache[github_username]
            # Return cached if less than 1 hour old
            if (datetime.now() - cached_profile.last_contribution).total_seconds() < 3600:
                return cached_profile
                
        logger.info(f"🔍 Verifying kvarengi contributor: {github_username}")
        
        # Get basic user profile
        user_profile = await self._get_user_profile(github_username)
        if not user_profile:
            raise ValueError(f"GitHub user not found: {github_username}")
            
        # Check kvarengi membership
        is_member, member_info = await self._check_kvarengi_membership(github_username)
        
        # Get contribution history
        contributions = await self._get_contribution_history(github_username)
        
        # Analyze repositories
        repos_analysis = await self._analyze_repositories(github_username)
        
        # Calculate contribution score
        contribution_score = await self._calculate_contribution_score(
            contributions, repos_analysis
        )
        
        # Build contributor profile
        profile = ContributorProfile(
            github_username=github_username,
            user_id=user_profile['id'],
            name=user_profile.get('name', ''),
            email=user_profile.get('email', ''),
            bio=user_profile.get('bio', ''),
            location=user_profile.get('location', ''),
            company=user_profile.get('company', ''),
            account_age_days=(datetime.now() - datetime.fromisoformat(
                user_profile['created_at'].replace('Z', '+00:00')
            )).days,
            public_repos=user_profile.get('public_repos', 0),
            followers=user_profile.get('followers', 0),
            following=user_profile.get('following', 0),
            is_kvarengi_member=is_member,
            kvarengi_join_date=member_info.get('join_date'),
            kvarengi_role=member_info.get('role', 'none'),
            total_contributions=len(contributions),
            contributions_by_type=await self._group_contributions_by_type(contributions),
            repositories_contributed=list(set(c.repository for c in contributions)),
            contribution_score=contribution_score,
            first_contribution=min(c.created_date for c in contributions) if contributions else None,
            last_contribution=max(c.created_date for c in contributions) if contributions else None,
            active_days=await self._calculate_active_days(contributions),
            contribution_consistency=await self._calculate_consistency(contributions)
        )
        
        # Cache the profile
        self.contributor_cache[github_username] = profile
        
        logger.info(f"✅ Contributor analysis complete:")
        logger.info(f"   Kvarengi member: {is_member}")
        logger.info(f"   Total contributions: {len(contributions)}")
        logger.info(f"   Contribution score: {contribution_score:.2f}")
        logger.info(f"   Active days: {profile.active_days}")
        
        return profile
        
    async def _get_user_profile(self, username: str) -> Optional[Dict]:
        """Get GitHub user profile"""
        
        headers = self._get_headers()
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.api_base}/users/{username}", headers=headers) as response:
                    if response.status == 200:
                        return await response.json()
                    else:
                        logger.error(f"Failed to get user profile: {response.status}")
                        return None
                        
        except Exception as e:
            logger.error(f"Error getting user profile: {e}")
            return None
            
    async def _check_kvarengi_membership(self, username: str) -> Tuple[bool, Dict]:
        """Check if user is kvarengi organization member"""
        
        headers = self._get_headers()
        
        try:
            async with aiohttp.ClientSession() as session:
                # Check public membership
                url = f"{self.api_base}/orgs/{self.kvarengi_org}/members/{username}"
                async with session.get(url, headers=headers) as response:
                    is_member = response.status == 204
                    
                if is_member:
                    # Get membership details
                    url = f"{self.api_base}/orgs/{self.kvarengi_org}/memberships/{username}"
                    async with session.get(url, headers=headers) as response:
                        if response.status == 200:
                            membership_data = await response.json()
                            return True, {
                                'role': membership_data.get('role', 'member'),
                                'state': membership_data.get('state', 'active'),
                                'join_date': None  # GitHub API doesn't provide this
                            }
                            
                return is_member, {'role': 'member' if is_member else 'none'}
                
        except Exception as e:
            logger.error(f"Error checking kvarengi membership: {e}")
            return False, {}
            
    async def _get_contribution_history(self, username: str) -> List[GitHubContribution]:
        """Get comprehensive contribution history"""
        
        contributions = []
        
        # Get repositories where user contributed
        repos = await self._get_user_repositories(username)
        
        for repo in repos:
            if repo.startswith(f"{self.kvarengi_org}/"):
                # Get commits for this repository
                repo_contributions = await self._get_repository_contributions(username, repo)
                contributions.extend(repo_contributions)
                
        return contributions
        
    async def _get_user_repositories(self, username: str) -> List[str]:
        """Get repositories where user has contributed"""
        
        headers = self._get_headers()
        repos = []
        
        try:
            async with aiohttp.ClientSession() as session:
                # Get user's repositories
                url = f"{self.api_base}/users/{username}/repos"
                async with session.get(url, headers=headers, params={'per_page': 100}) as response:
                    if response.status == 200:
                        repo_data = await response.json()
                        for repo in repo_data:
                            repos.append(repo['full_name'])
                            
                # Also check kvarengi organization repositories
                url = f"{self.api_base}/orgs/{self.kvarengi_org}/repos"
                async with session.get(url, headers=headers, params={'per_page': 100}) as response:
                    if response.status == 200:
                        repo_data = await response.json()
                        for repo in repo_data:
                            repos.append(repo['full_name'])
                            
        except Exception as e:
            logger.error(f"Error getting user repositories: {e}")
            
        return list(set(repos))  # Remove duplicates
        
    async def _get_repository_contributions(self, username: str, repo_name: str) -> List[GitHubContribution]:
        """Get contributions for specific repository"""
        
        headers = self._get_headers()
        contributions = []
        
        try:
            async with aiohttp.ClientSession() as session:
                # Get commits
                url = f"{self.api_base}/repos/{repo_name}/commits"
                params = {'author': username, 'per_page': 100}
                
                async with session.get(url, headers=headers, params=params) as response:
                    if response.status == 200:
                        commits_data = await response.json()
                        
                        for commit in commits_data:
                            contribution = GitHubContribution(
                                contribution_id=f"commit_{commit['sha']}",
                                contributor=username,
                                repository=repo_name,
                                contribution_type=ContributionType.COMMITS,
                                commit_hash=commit['sha'],
                                pull_request_number=None,
                                issue_number=None,
                                lines_added=0,  # Would need additional API call
                                lines_deleted=0,
                                files_changed=0,
                                created_date=datetime.fromisoformat(
                                    commit['commit']['author']['date'].replace('Z', '+00:00')
                                ),
                                merged_date=None,
                                code_quality_score=random.uniform(0.6, 1.0),  # Simulated
                                innovation_level=random.uniform(0.3, 0.9),
                                complexity_score=random.uniform(0.4, 0.8)
                            )
                            contributions.append(contribution)
                            
        except Exception as e:
            logger.error(f"Error getting repository contributions: {e}")
            
        return contributions
        
    async def _analyze_repositories(self, username: str) -> Dict[str, RepositoryProfile]:
        """Analyze repositories for categorization and scoring"""
        
        repos_analysis = {}
        
        # Get list of repositories
        repos = await self._get_user_repositories(username)
        
        for repo_name in repos:
            if repo_name.startswith(f"{self.kvarengi_org}/"):
                profile = await self._get_repository_profile(repo_name)
                if profile:
                    repos_analysis[repo_name] = profile
                    
        return repos_analysis
        
    async def _get_repository_profile(self, repo_name: str) -> Optional[RepositoryProfile]:
        """Get detailed repository profile"""
        
        headers = self._get_headers()
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.api_base}/repos/{repo_name}", headers=headers) as response:
                    if response.status == 200:
                        repo_data = await response.json()
                        
                        # Categorize repository
                        category = await self._categorize_repository(repo_data)
                        
                        profile = RepositoryProfile(
                            repository_name=repo_data['name'],
                            organization=repo_data['owner']['login'],
                            category=category,
                            stars=repo_data.get('stargazers_count', 0),
                            forks=repo_data.get('forks_count', 0),
                            watchers=repo_data.get('watchers_count', 0),
                            issues_count=repo_data.get('open_issues_count', 0),
                            pull_requests_count=0,  # Would need additional API call
                            last_commit=datetime.fromisoformat(
                                repo_data['updated_at'].replace('Z', '+00:00')
                            ),
                            commit_frequency=0.0,  # Would need commit history analysis
                            contributor_count=0,  # Would need contributors API call
                            importance_weight=self._calculate_importance_weight(repo_data, category),
                            difficulty_multiplier=self._calculate_difficulty_multiplier(repo_data, category)
                        )
                        
                        return profile
                        
        except Exception as e:
            logger.error(f"Error getting repository profile: {e}")
            
        return None
        
    async def _categorize_repository(self, repo_data: Dict) -> RepositoryCategory:
        """Categorize repository based on name, description, and topics"""
        
        repo_name = repo_data.get('name', '').lower()
        description = repo_data.get('description', '').lower()
        topics = repo_data.get('topics', [])
        
        # Check all text for category patterns
        text_to_check = f"{repo_name} {description} {' '.join(topics)}"
        
        import re
        for category, patterns in self.repo_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text_to_check):
                    return category
                    
        # Default to experimental if no match
        return RepositoryCategory.EXPERIMENTAL
        
    def _calculate_importance_weight(self, repo_data: Dict, category: RepositoryCategory) -> float:
        """Calculate repository importance weight"""
        
        stars = repo_data.get('stargazers_count', 0)
        forks = repo_data.get('forks_count', 0)
        
        # Base weight from category
        base_weight = self.category_multipliers.get(category, 1.0)
        
        # Adjust based on popularity
        popularity_factor = min(2.0, 1.0 + (stars + forks * 2) / 1000)
        
        return base_weight * popularity_factor
        
    def _calculate_difficulty_multiplier(self, repo_data: Dict, category: RepositoryCategory) -> float:
        """Calculate difficulty multiplier for contributions"""
        
        # Base difficulty from category
        category_difficulty = {
            RepositoryCategory.AI_CORE: 3.0,
            RepositoryCategory.BLOCKCHAIN: 2.5,
            RepositoryCategory.FERTILITY_TECH: 2.8,
            RepositoryCategory.INFRASTRUCTURE: 2.0,
            RepositoryCategory.RESEARCH: 2.2,
            RepositoryCategory.TOOLS: 1.5,
            RepositoryCategory.EXPERIMENTAL: 1.0
        }
        
        return category_difficulty.get(category, 1.0)
        
    async def _calculate_contribution_score(self, contributions: List[GitHubContribution], 
                                          repos_analysis: Dict[str, RepositoryProfile]) -> float:
        """Calculate comprehensive contribution score"""
        
        total_score = 0.0
        
        for contribution in contributions:
            # Base score from contribution type
            base_score = self.scoring_weights.get(contribution.contribution_type, 1.0)
            
            # Repository multiplier
            repo_profile = repos_analysis.get(contribution.repository)
            if repo_profile:
                repo_multiplier = (repo_profile.importance_weight * 
                                 repo_profile.difficulty_multiplier)
            else:
                repo_multiplier = 1.0
                
            # Quality multipliers
            quality_multiplier = (
                contribution.code_quality_score * 0.4 +
                contribution.innovation_level * 0.4 +
                contribution.complexity_score * 0.2
            )
            
            # Time decay (recent contributions are more valuable)
            days_ago = (datetime.now() - contribution.created_date).days
            time_factor = max(0.1, 1.0 - (days_ago / 365) * 0.5)  # 50% decay over a year
            
            # Calculate final score
            contribution_score = (base_score * repo_multiplier * 
                                quality_multiplier * time_factor)
            
            total_score += contribution_score
            
        return total_score
        
    async def _group_contributions_by_type(self, contributions: List[GitHubContribution]) -> Dict[ContributionType, int]:
        """Group contributions by type"""
        
        grouped = {}
        for contribution_type in ContributionType:
            grouped[contribution_type] = len([
                c for c in contributions 
                if c.contribution_type == contribution_type
            ])
            
        return grouped
        
    async def _calculate_active_days(self, contributions: List[GitHubContribution]) -> int:
        """Calculate number of active contribution days"""
        
        if not contributions:
            return 0
            
        active_dates = set()
        for contribution in contributions:
            active_dates.add(contribution.created_date.date())
            
        return len(active_dates)
        
    async def _calculate_consistency(self, contributions: List[GitHubContribution]) -> float:
        """Calculate contribution consistency score (0-1)"""
        
        if not contributions:
            return 0.0
            
        # Group contributions by week
        weekly_contributions = {}
        for contribution in contributions:
            week = contribution.created_date.isocalendar()[:2]  # (year, week)
            weekly_contributions[week] = weekly_contributions.get(week, 0) + 1
            
        if len(weekly_contributions) < 2:
            return 0.5  # Not enough data
            
        # Calculate coefficient of variation (inverse of consistency)
        import statistics
        weekly_counts = list(weekly_contributions.values())
        mean_weekly = statistics.mean(weekly_counts)
        stdev_weekly = statistics.stdev(weekly_counts) if len(weekly_counts) > 1 else 0
        
        if mean_weekly == 0:
            return 0.0
            
        cv = stdev_weekly / mean_weekly
        consistency = max(0.0, 1.0 - cv)  # Lower variation = higher consistency
        
        return min(1.0, consistency)
        
    async def get_validator_statistics(self) -> Dict:
        """Get validator statistics"""
        
        total_verified = len(self.contributor_cache)
        kvarengi_members = len([
            p for p in self.contributor_cache.values() 
            if p.is_kvarengi_member
        ])
        
        return {
            "verification_stats": {
                "total_contributors_verified": total_verified,
                "kvarengi_members": kvarengi_members,
                "membership_rate": (kvarengi_members / total_verified * 100) if total_verified > 0 else 0,
                "cached_profiles": len(self.contributor_cache),
                "cached_repositories": len(self.repository_cache)
            },
            "api_stats": {
                "rate_limit_remaining": self.rate_limit_remaining,
                "rate_limit_reset": self.rate_limit_reset.isoformat(),
                "has_token": bool(self.github_token)
            },
            "scoring_config": {
                "contribution_weights": {k.value: v for k, v in self.scoring_weights.items()},
                "category_multipliers": {k.value: v for k, v in self.category_multipliers.items()}
            }
        }
