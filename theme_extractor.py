#!/usr/bin/env python3
"""
Generalized LLM-Based Theme Extraction System

A production-ready pipeline that ingests articles from any target website,
extracts clean text, uses open-source LLMs to identify high-level themes,
and outputs structured summaries for reporting and presentation.

Author: Data Science Internship Project
"""

import requests
from bs4 import BeautifulSoup
import time
import json
import logging
import yaml
from typing import List, Dict, Optional, Tuple, Any
from urllib.parse import urljoin, urlparse
import re
from dataclasses import dataclass, asdict
from datetime import datetime
import pandas as pd
import numpy as np
from collections import Counter
import warnings
import os
from pathlib import Path
import asyncio
import aiohttp
from concurrent.futures import ThreadPoolExecutor, as_completed

warnings.filterwarnings("ignore")

# Configure logging
logging.basicConfig(
    level=logging.WARNING,  # Default to WARNING - only show important messages
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('theme_analysis.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Global availability flags
OPENAI_AVAILABLE = False
GEMINI_AVAILABLE = False
OPENROUTER_AVAILABLE = False

# Load environment variables
try:
    from dotenv import load_dotenv
    load_dotenv()
    logger.debug("📄 Loaded environment variables from .env file")
except ImportError:
    logger.debug("💡 python-dotenv not available, using system environment variables")

# Try to import LLM libraries
try:
    import openai
    OPENAI_AVAILABLE = True
    logger.debug("✅ OpenAI library available")
except ImportError:
    logger.debug("⚠️  OpenAI library not available. Install with: pip install openai")

try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
    logger.debug("✅ Google Gemini library available")
except ImportError:
    logger.debug("⚠️  Google Gemini library not available. Install with: pip install google-generativeai")

# OpenRouter uses OpenAI library, so we check for OpenAI
try:
    import openai
    OPENROUTER_AVAILABLE = True
    logger.debug("✅ OpenRouter support available (via OpenAI library)")
except ImportError:
    logger.debug("⚠️  OpenRouter support not available. Install with: pip install openai")

# Import advanced analytics
try:
    from advanced_analytics import AdvancedAnalytics
    ADVANCED_ANALYTICS_AVAILABLE = True
    logger.debug("✅ Advanced analytics module available")
except ImportError:
    ADVANCED_ANALYTICS_AVAILABLE = False
    logger.debug("⚠️  Advanced analytics module not available. Install required packages.")

# Advanced analytics integration
try:
    from advanced_clustering import AdvancedContentClustering
    ADVANCED_CLUSTERING_AVAILABLE = True
    logger.debug("✅ Advanced clustering module available")
except ImportError:
    ADVANCED_CLUSTERING_AVAILABLE = False
    logger.debug("⚠️  Advanced clustering module not available")


@dataclass
class Article:
    """Data class to represent a scraped article"""
    title: str
    url: str
    content: str
    publish_date: Optional[str] = None
    author: Optional[str] = None
    category: Optional[str] = None
    themes: Optional[List[str]] = None
    summary: Optional[str] = None
    word_count: Optional[int] = None
    extraction_timestamp: Optional[str] = None

@dataclass
class AnalysisResult:
    """Data class to represent analysis results"""
    analysis_date: str
    total_articles: int
    articles: List[Article]
    summary_stats: Dict[str, Any]
    theme_analysis: Dict[str, Any]
    advanced_analytics: Optional[Dict[str, Any]] = None

class ConfigManager:
    """Manages configuration loading and validation"""
    
    def __init__(self, config_path: str = "config.yaml"):
        self.config_path = config_path
        self.config = self._load_config()
        self._validate_config()
    
    def _load_config(self) -> Dict:
        """Load configuration from YAML file"""
        try:
            with open(self.config_path, 'r') as file:
                config = yaml.safe_load(file)
            logger.info(f"✅ Loaded configuration from {self.config_path}")
            return config
        except FileNotFoundError:
            logger.warning(f"⚠️  Config file {self.config_path} not found, using defaults")
            return self._get_default_config()
        except yaml.YAMLError as e:
            logger.error(f"❌ Error parsing config file: {e}")
            return self._get_default_config()
    
    def _get_default_config(self) -> Dict:
        """Return default configuration"""
        return {
            'target_website': {
                'base_url': 'https://example.com',
                'max_articles': 20,
                'request_delay': 1.0,
                'timeout': 10
            },
            'content_extraction': {
                'selectors': {
                    'title': ['h1', 'title'],
                    'content': ['article', '.content', 'main'],
                    'author': ['.author', '.byline'],
                    'publish_date': ['.date', 'time'],
                    'category': ['.category', '.section']
                }
            },
            'llm': {
                'preferred_provider': 'auto'
            },
            'output': {
                'formats': ['json']
            }
        }
    
    def _validate_config(self):
        """Validate configuration parameters"""
        required_sections = ['target_website', 'content_extraction', 'llm', 'output']
        for section in required_sections:
            if section not in self.config:
                logger.warning(f"⚠️  Missing config section: {section}")
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value using dot notation"""
        keys = key.split('.')
        value = self.config
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        return value

class URLCollector:
    """Collects article URLs from target website"""
    
    def __init__(self, config: ConfigManager):
        self.config = config
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        # Disable SSL verification for problematic sites
        self.session.verify = False
        # Suppress SSL warnings
        import urllib3
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
    
    def get_page_content(self, url: str) -> Optional[BeautifulSoup]:
        """Get page content with error handling"""
        try:
            response = self.session.get(url, timeout=self.config.get('target_website.timeout', 10))
            response.raise_for_status()
            return BeautifulSoup(response.content, 'html.parser')
        except Exception as e:
            logger.debug(f"Error fetching {url}: {e}")
            return None
    
    def extract_article_links(self, soup: BeautifulSoup, base_url: str) -> List[str]:
        """Extract article links from webpage"""
        article_links = []
        
        # Get include/exclude patterns from config
        include_patterns = self.config.get('target_website.url_patterns.include', [])
        exclude_patterns = self.config.get('target_website.url_patterns.exclude', [])
        
        # Find all links
        links = soup.find_all('a', href=True)
        
        for link in links:
            href = link.get('href')
            if href:
                full_url = urljoin(base_url, href)
                
                # Check if URL should be included
                if self._should_include_url(full_url, include_patterns, exclude_patterns):
                    # Additional filtering to ensure we get article URLs, not section pages
                    if self._is_article_url(full_url):
                        article_links.append(full_url)
        
        # Remove duplicates while preserving order
        seen = set()
        unique_links = []
        for link in article_links:
            if link not in seen:
                seen.add(link)
                unique_links.append(link)
        
        return unique_links
    
    def _should_include_url(self, url: str, include_patterns: List[str], exclude_patterns: List[str]) -> bool:
        """Check if URL should be included based on patterns"""
        url_lower = url.lower()
        base_url = self.config.get('target_website.base_url', '')
        
        # Always check domain restriction first
        if base_url:
            from urllib.parse import urlparse
            base_parsed = urlparse(base_url)
            url_parsed = urlparse(url)
            
            # Must be same domain
            if base_parsed.netloc != url_parsed.netloc:
                return False
            
            # Check if we should restrict to section
            if self.config.get('target_website.restrict_to_section', False):
                # Must start with the same path
                base_path = base_parsed.path.rstrip('/')
                url_path = url_parsed.path.rstrip('/')
                
                if base_path and not url_path.startswith(base_path):
                    return False
        
        # Check exclude patterns first
        for pattern in exclude_patterns:
            if re.search(pattern, url_lower):
                return False
        
        # If no include patterns specified, include all non-excluded URLs
        if not include_patterns:
            return True
        
        # Check include patterns
        for pattern in include_patterns:
            if re.search(pattern, url_lower):
                return True
        
        return False
    
    def _is_article_url(self, url: str) -> bool:
        """Check if URL points to an individual article rather than a section page"""
        # Get patterns from config (with defaults for backward compatibility)
        section_endings = self.config.get('target_website.article_filtering.section_endings', [
            '/health/',
            '/health/healthy-living/',
            '/health/conditions-treatments/',
            '/health/drugs-supplements/',
            '/health/healthcare/',
            '/membership/benefits/health/',
            '/health/conditions-treatments/hearing-resource-center/'
        ])
        
        section_substrings = self.config.get('target_website.article_filtering.section_substrings', [
            '#aarp-u-end-of-header',
            '/search', '/login', '/register', '/subscribe', '/donate', '/about', '/contact', 
            '/privacy', '/terms', '/sitemap', '/help', '/support', '/faq', '/careers', 
            '/advertise', '/newsletter', '/membership', '/join', '/signup', '/signin',
            '/logout', '/account', '/profile', '/settings', '/preferences', '/unsubscribe',
            '/legal', '/disclaimer', '/accessibility', '/cookie', '/gdpr', '/ccpa',
            '/feedback', '/report', '/error', '/404', '/500', '/maintenance',
            '/api/', '/admin/', '/wp-admin/', '/wp-login', '/xmlrpc', '/robots.txt',
            '/sitemap.xml', '/feed/', '/rss/', '/atom/', '/json/', '/ajax/',
            '/embed/', '/iframe/', '/widget/', '/player/', '/preview/',
            '/print/', '/pdf/', '/download/', '/file/', '/image/', '/video/',
            '/audio/', '/media/', '/assets/', '/static/', '/css/', '/js/',
            '/fonts/', '/icons/', '/images/', '/uploads/', '/files/',
            '/category/', '/tag/', '/author/', '/archive/', '/page/',
            '/redirect/', '/goto/', '/link/', '/exit/', '/external/',
            '/share/', '/social/', '/facebook/', '/twitter/', '/linkedin/',
            '/pinterest/', '/instagram/', '/youtube/', '/tiktok/',
            '/comment/', '/reply/', '/vote/', '/rate/', '/review/',
            '/bookmark/', '/favorite/', '/save/', '/like/', '/follow/',
            '/calendar/', '/event/', '/webinar/', '/podcast/', '/newsletter/',
            '/magazine/', '/digital-edition/', '/e-edition/', '/flipbook/',
            '/games/', '/puzzles/', '/crossword/', '/sudoku/', '/quiz/',
            '/calculator/', '/tool/', '/widget/', '/app/', '/mobile/',
            '/tablet/', '/desktop/', '/browser/', '/plugin/', '/extension/'
        ])
        
        article_indicators = self.config.get('target_website.article_filtering.article_indicators', [
            '/article/', '/story/', '/news/', '/blog/', '/post/', '/content/', '/read/',
            '/202', '/2023/', '/2024/', '/2025/', '/2026/',  # Date patterns
            '/health/', '/wellness/', '/fitness/', '/nutrition/', '/medical/', '/disease/',
            '/condition/', '/treatment/', '/symptom/', '/drug/', '/medication/', '/vaccine/',
            '/mental-health/', '/caregiving/', '/aging/', '/senior/', '/elderly/',
            '/medicare/', '/insurance/', '/healthcare/', '/doctor/', '/hospital/',
            '/research/', '/study/', '/science/', '/breakthrough/', '/discovery/',
            '/tips/', '/advice/', '/guide/', '/how-to/', '/what-is/', '/why-',
            '/benefits/', '/risks/', '/side-effects/', '/prevention/', '/diagnosis/',
            '/lifestyle/', '/diet/', '/exercise/', '/sleep/', '/stress/', '/anxiety/',
            '/depression/', '/alzheimer/', '/dementia/', '/cancer/', '/diabetes/',
            '/heart/', '/stroke/', '/blood-pressure/', '/cholesterol/', '/weight/',
            '/pain/', '/arthritis/', '/osteoporosis/', '/vision/', '/hearing/',
            '/skin/', '/beauty/', '/hair/', '/dental/', '/oral-health/',
            '/supplements/', '/vitamins/', '/herbs/', '/natural/', '/alternative/',
            '/covid/', '/coronavirus/', '/pandemic/', '/vaccine/', '/booster/',
            '/flu/', '/cold/', '/infection/', '/virus/', '/bacteria/', '/immune/'
        ])
        
        # Exclude URLs that are likely section pages
        for ending in section_endings:
            if url.endswith(ending):
                return False
        for substr in section_substrings:
            if substr in url:
                return False
        
        # Include URLs that look like articles
        for indicator in article_indicators:
            if indicator in url:
                return True
        
        # If URL has a longer path (more than 2 levels), it's likely an article
        path_parts = urlparse(url).path.strip('/').split('/')
        if len(path_parts) >= 3:
            return True
        
        return False
    
    def _is_valid_article_content(self, soup: BeautifulSoup, url: str) -> bool:
        """Check if the page contains valid article content"""
        if not soup:
            return False
        
        # Check for common non-article indicators in title
        title = soup.find('title')
        if title:
            title_text = title.get_text().lower()
            non_article_titles = [
                'login', 'sign in', 'register', 'sign up', 'subscribe', 'membership',
                'contact us', 'about us', 'privacy policy', 'terms of service',
                'terms and conditions', 'cookie policy', 'sitemap', 'search results',
                'page not found', '404', 'error', 'maintenance', 'coming soon',
                'newsletter', 'unsubscribe', 'feedback', 'help', 'support', 'faq',
                'careers', 'jobs', 'advertise', 'media kit', 'press', 'legal',
                'disclaimer', 'accessibility', 'category', 'archive', 'tag',
                'author', 'all articles', 'browse', 'directory', 'index'
            ]
            
            for indicator in non_article_titles:
                if indicator in title_text:
                    return False
        
        # Check for article content indicators
        content_indicators = [
            'article', 'main', '.content', '.post', '.story', '.news',
            '.article-body', '.entry-content', '.post-content', '.story-body',
            '[role="main"]', '[role="article"]', '.main-content', '.page-content'
        ]
        
        article_content = None
        for selector in content_indicators:
            article_content = soup.select_one(selector)
            if article_content:
                break
        
        if not article_content:
            return False
        
        # Check content length (should be substantial for an article)
        content_text = article_content.get_text().strip()
        min_length = self.config.get('target_website.article_filtering.min_content_length', 200)
        if len(content_text) < min_length:
            return False
        
        # Check for navigation/menu indicators (suggests it's not an article)
        navigation_indicators = [
            '.navigation', '.nav', '.menu', '.sidebar', '.footer',
            '.header', '.breadcrumb', '.pagination', '.search-form',
            '.login-form', '.signup-form', '.newsletter-form'
        ]
        
        # If the page is mostly navigation, it's probably not an article
        nav_content_length = 0
        for selector in navigation_indicators:
            nav_elements = soup.select(selector)
            for nav in nav_elements:
                nav_content_length += len(nav.get_text())
        
        # If navigation content is more than the configured ratio of total content, skip
        max_nav_ratio = self.config.get('target_website.article_filtering.max_navigation_ratio', 0.5)
        if nav_content_length > len(content_text) * max_nav_ratio:
            return False
        
        return True
    
    def collect_urls(self, max_articles: int = None) -> List[str]:
        """Collect article URLs from target website"""
        base_url = self.config.get('target_website.base_url')
        max_articles = max_articles or self.config.get('target_website.max_articles', 50)
        
        logger.info(f"🚀 Starting URL collection from {base_url}")
        
        soup = self.get_page_content(base_url)
        if not soup:
            return []
        
        article_links = self.extract_article_links(soup, base_url)
        logger.info(f"📄 Found {len(article_links)} potential article links")
        
        # Validate article links by checking a sample of them
        validated_links = []
        check_count = min(max_articles * 2, len(article_links))  # Check up to 2x the needed amount
        
        print(f"🔍 Validating article links (checking {check_count} potential articles)...")
        
        for i, link in enumerate(article_links[:check_count]):
            if len(validated_links) >= max_articles:
                break
                
            # Show progress every 10 validations or at milestones
            if i % 10 == 0 or i == check_count - 1:
                progress = (i + 1) / check_count * 100
                print(f"   📊 Validation progress: {progress:.1f}% ({i+1}/{check_count}) - Found {len(validated_links)} valid articles")
                
            # Quick validation check
            link_soup = self.get_page_content(link)
            if link_soup and self._is_valid_article_content(link_soup, link):
                validated_links.append(link)
                logger.debug(f"✅ Valid article: {link}")
            else:
                logger.debug(f"❌ Invalid article: {link}")
            
            # Add delay between requests
            time.sleep(self.config.get('target_website.request_delay', 1.0))
        
        print(f"✅ URL collection complete! Found {len(validated_links)} valid articles to analyze")
        logger.info(f"📄 Validated {len(validated_links)} article links")
        
        return validated_links

class ContentExtractor:
    """Extracts clean content from article pages"""
    
    def __init__(self, config: ConfigManager):
        self.config = config
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        # Disable SSL verification for problematic sites
        self.session.verify = False
        # Suppress SSL warnings
        import urllib3
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
    
    def get_page_content(self, url: str) -> Optional[BeautifulSoup]:
        """Get page content with error handling"""
        try:
            response = self.session.get(url, timeout=self.config.get('target_website.timeout', 10))
            response.raise_for_status()
            return BeautifulSoup(response.content, 'html.parser')
        except Exception as e:
            logger.debug(f"Error fetching {url}: {e}")
            return None
    
    def extract_article(self, url: str) -> Optional[Article]:
        """Extract article content from URL"""
        soup = self.get_page_content(url)
        if not soup:
            return None
        
        # First, validate that this is actually an article page (if enabled)
        if self.config.get('target_website.article_filtering.validate_content', True):
            url_collector = URLCollector(self.config)
            if not url_collector._is_valid_article_content(soup, url):
                logger.debug(f"Skipping non-article page: {url}")
                return None
        
        # Extract title
        title = self._extract_title(soup)
        if not title:
            return None
        
        # Extract content
        content = self._extract_content(soup)
        if not content:
            return None
        
        # Extract metadata
        author = self._extract_author(soup)
        publish_date = self._extract_publish_date(soup)
        category = self._extract_category(soup)
        
        # Calculate basic metrics
        word_count = len(content.split())
        
        return Article(
            title=title,
            url=url,
            content=content,
            author=author,
            publish_date=publish_date,
            category=category,
            word_count=word_count,
            extraction_timestamp=datetime.now().isoformat()
        )
    
    def _extract_title(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract article title"""
        selectors = self.config.get('content_extraction.selectors.title', ['h1', 'title'])
        
        for selector in selectors:
            element = soup.select_one(selector)
            if element:
                title = element.get_text().strip()
                if title and len(title) > 5:
                    return title
        
        return None
    
    def _extract_content(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract article content"""
        selectors = self.config.get('content_extraction.selectors.content', ['article', '.content', 'main'])
        
        for selector in selectors:
            element = soup.select_one(selector)
            if element:
                content = self._clean_content(element.get_text())
                if self._is_valid_content(content):
                    return content
        
        # Fallback: extract from paragraphs
        paragraphs = soup.find_all('p')
        if paragraphs:
            content = ' '.join([p.get_text().strip() for p in paragraphs])
            content = self._clean_content(content)
            if self._is_valid_content(content):
                return content
        
        return None
    
    def _extract_author(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract article author"""
        selectors = self.config.get('content_extraction.selectors.author', ['.author', '.byline'])
        
        for selector in selectors:
            element = soup.select_one(selector)
            if element:
                author = element.get_text().strip()
                if author and len(author) > 2:
                    return author
        
        return None
    
    def _extract_publish_date(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract publish date"""
        selectors = self.config.get('content_extraction.selectors.publish_date', ['.date', 'time'])
        
        for selector in selectors:
            element = soup.select_one(selector)
            if element:
                date = element.get_text().strip()
                if date and len(date) > 5:
                    return date
        
        return None
    
    def _extract_category(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract article category"""
        selectors = self.config.get('content_extraction.selectors.category', ['.category', '.section'])
        
        for selector in selectors:
            element = soup.select_one(selector)
            if element:
                category = element.get_text().strip()
                if category and len(category) > 2:
                    # Filter out AARP membership marketing text
                    if self._is_valid_category(category):
                        return category
        
        # Try to extract category from breadcrumbs
        breadcrumb_selectors = ['.breadcrumb', '.breadcrumbs', '.nav-breadcrumb']
        for selector in breadcrumb_selectors:
            element = soup.select_one(selector)
            if element:
                breadcrumb_text = element.get_text().strip()
                if breadcrumb_text and len(breadcrumb_text) > 2:
                    # Extract the last meaningful part of breadcrumb
                    parts = [part.strip() for part in breadcrumb_text.split('>') if part.strip()]
                    if parts:
                        last_part = parts[-1]
                        if self._is_valid_category(last_part):
                            return last_part
        
        return None
    
    def _is_valid_category(self, category: str) -> bool:
        """Check if category text is valid (not marketing text)"""
        # Filter out AARP membership marketing text
        invalid_patterns = [
            r'AARP MEMBERSHIP',
            r'Join AARP',
            r'Renew Now',
            r'Join Now',
            r'Gain instant access',
            r'exclusive products',
            r'hundreds of discounts',
            r'free second membership',
            r'AARP The Magazine',
            r'Sign up for automatic renewal',
            r'just \$15 for your first year'
        ]
        
        category_lower = category.lower()
        for pattern in invalid_patterns:
            if re.search(pattern, category_lower):
                return False
        
        # Category should be reasonably short (not a long marketing text)
        if len(category) > 100:
            return False
        
        # Category should not contain excessive whitespace or newlines
        if category.count('\n') > 2:
            return False
        
        return True
    
    def _clean_content(self, text: str) -> str:
        """Clean extracted content"""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        text = text.strip()
        
        # Remove common unwanted content
        unwanted_patterns = [
            r'CONTENT CONTINUES AFTER ADVERTISEMENT',
            r'ADVERTISEMENT',
            r'Subscribe to our newsletter',
            r'Follow us on',
            r'Share this article',
            r'Related articles',
            r'Read more',
            r'Click here',
            r'javascript must be enabled',
            r'please enable javascript'
        ]
        
        for pattern in unwanted_patterns:
            text = re.sub(pattern, '', text, flags=re.IGNORECASE)
        
        return text.strip()
    
    def _is_valid_content(self, content: str) -> bool:
        """Check if content is valid"""
        min_length = self.config.get('content_extraction.cleaning.min_content_length', 100)
        max_length = self.config.get('content_extraction.cleaning.max_content_length', 10000)
        
        if not content:
            return False
        
        word_count = len(content.split())
        return min_length <= word_count <= max_length

class ThemeAnalyzer:
    """Analyzes articles to extract themes using LLMs"""
    
    def __init__(self, config: ConfigManager):
        self.config = config
        self.setup_providers()
    
    def setup_providers(self):
        """Setup LLM providers"""
        self.providers = {}
        
        # Setup OpenAI (Preferred)
        openai_key = os.getenv('OPENAI_API_KEY') or self.config.get('llm.api_keys.openai', '')
        if OPENAI_AVAILABLE and openai_key:
            try:
                from openai import OpenAI
                client = OpenAI(api_key=openai_key)
                self.providers['openai'] = {
                    'available': True,
                    'model': self.config.get('llm.openai.model', 'gpt-3.5-turbo'),
                    'client': client
                }
                logger.info("✅ OpenAI provider configured (preferred)")
            except Exception as e:
                logger.debug(f"⚠️  OpenAI setup failed: {e}")
        else:
            logger.debug("⚠️  OpenAI API key not found (set in config.yaml or OPENAI_API_KEY environment variable)")
        
        # Setup Gemini (Fallback)
        gemini_key = os.getenv('GEMINI_API_KEY') or self.config.get('llm.api_keys.gemini', '')
        if GEMINI_AVAILABLE and gemini_key:
            try:
                import genai
                genai.configure(api_key=gemini_key)
                self.providers['gemini'] = {
                    'available': True,
                    'model': self.config.get('llm.gemini.model', 'gemini-pro')
                }
                logger.info("✅ Google Gemini provider configured")
            except Exception as e:
                logger.debug(f"⚠️  Gemini setup failed: {e}")
        else:
            logger.debug("⚠️  Gemini API key not found (set in config.yaml or GEMINI_API_KEY environment variable)")
        
        # Setup OpenRouter (Open Source Models Backup)
        openrouter_key = os.getenv('OPENROUTER_API_KEY') or self.config.get('llm.api_keys.openrouter', '')
        if OPENROUTER_AVAILABLE and openrouter_key:
            try:
                import openai
                self.providers['openrouter'] = {
                    'available': True,
                    'api_key': openrouter_key,
                    'models': self.config.get('llm.openrouter.models', {
                        'primary': 'meta-llama/llama-3.3-70b-instruct:free',
                        'fallback': 'mistralai/mistral-7b-instruct'
                    })
                }
                logger.info("✅ OpenRouter provider configured (open-source models backup)")
            except Exception as e:
                logger.debug(f"⚠️  OpenRouter setup failed: {e}")
        else:
            logger.debug("⚠️  OpenRouter API key not found (set in config.yaml or OPENROUTER_API_KEY environment variable)")
        
        if not self.providers:
            logger.debug("⚠️  No LLM providers available, will use universal keyword extraction")
        else:
            logger.info(f"🤖 Available providers: {', '.join(self.providers.keys())}")
            if 'openai' in self.providers:
                logger.info("🎯 OpenAI will be used as primary provider")
            elif 'gemini' in self.providers:
                logger.info("🎯 Gemini will be used as primary provider")
            elif 'openrouter' in self.providers:
                logger.info("🎯 OpenRouter will be used as primary provider")
    
    def extract_themes(self, content: str, title: str = "") -> Dict[str, Any]:
        """Extract themes from article content"""
        preferred_provider = self.config.get('llm.preferred_provider', 'auto')
        
        # Try preferred provider first
        if preferred_provider != 'auto' and preferred_provider in self.providers:
            if self.providers[preferred_provider]['available']:
                result = self._extract_with_provider(preferred_provider, content, title)
                if result:
                    return result
        
        # Try OpenAI first (preferred), then Gemini, then OpenRouter
        for provider in ['openai', 'gemini', 'openrouter']:
            if provider in self.providers and self.providers[provider]['available']:
                result = self._extract_with_provider(provider, content, title)
                if result:
                    return result
        
        # Fallback to universal keyword extraction
        logger.debug("⚠️  No LLM providers available, using universal keyword extraction")
        return self._extract_themes_keywords(content, title)
    
    def _extract_with_provider(self, provider: str, content: str, title: str) -> Optional[Dict[str, Any]]:
        """Extract themes using specific provider"""
        try:
            if provider == 'openai':
                return self._extract_themes_openai(content, title)
            elif provider == 'gemini':
                return self._extract_themes_gemini(content, title)
            elif provider == 'openrouter':
                return self._extract_themes_openrouter(content, title)
        except Exception as e:
            # Check if it's a rate limit or API failure and handle quietly
            error_str = str(e)
            if any(keyword in error_str.lower() for keyword in ['rate limit', '429', 'quota', 'billing', 'api key']):
                logger.debug(f"API issue with {provider}: {e}")
            else:
                logger.debug(f"Error with {provider}: {e}")
            return None
    
    def _extract_themes_openai(self, content: str, title: str = "") -> Dict[str, Any]:
        """Extract themes using OpenAI"""
        prompt = self.config.get('llm.prompts.theme_extraction', '').format(
            title=title, content=content[:2000]  # Limit content length
        )
        
        client = self.providers['openai']['client']
        
        response = client.chat.completions.create(
            model=self.providers['openai']['model'],
            messages=[
                {"role": "system", "content": "You are an expert in analyzing articles and identifying their most important key themes. For each article, extract 3-5 high-level, non-redundant themes that capture the main ideas, concepts, or trends. Each theme should be concise, human-readable, and useful for understanding the article's core message. Avoid generic or overly broad topics, and do not simply list keywords. Focus on the 'big ideas' that would be valuable for executive summaries or trend analysis. IMPORTANT: Return ONLY the themes as a JSON array of strings. Do not include any explanatory text, headers, or instructions in your response."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=self.config.get('llm.openai.max_tokens', 500),
            temperature=self.config.get('llm.openai.temperature', 0.3)
        )
        
        themes_text = response.choices[0].message.content.strip()
        themes = self._parse_themes_response(themes_text)
        
        return {
            'themes': themes,
            'provider': 'openai',
            'model': self.providers['openai']['model']
        }
    
    def _extract_themes_gemini(self, content: str, title: str = "") -> Dict[str, Any]:
        """Extract themes using Google Gemini"""
        prompt = self.config.get('llm.prompts.theme_extraction', '').format(
            title=title, content=content[:2000]
        )
        
        model = genai.GenerativeModel(self.providers['gemini']['model'])
        response = model.generate_content(prompt)
        
        themes_text = response.text.strip()
        themes = self._parse_themes_response(themes_text)
        
        return {
            'themes': themes,
            'provider': 'gemini',
            'model': self.providers['gemini']['model']
        }
    
    def _extract_themes_openrouter(self, content: str, title: str = "") -> Dict[str, Any]:
        """Extract themes using OpenRouter with open-source models"""
        prompt = self.config.get('llm.prompts.theme_extraction', '').format(
            title=title, content=content[:2000]
        )
        
        from openai import OpenAI
        
        # Try primary model first, then fallback models
        models = self.providers['openrouter']['models']
        api_key = self.providers['openrouter']['api_key']
        
        # Create OpenAI client with OpenRouter base URL
        client = OpenAI(
            api_key=api_key,
            base_url="https://openrouter.ai/api/v1"
        )
        
        for model_type, model_name in [('primary', models['primary']), ('fallback', models['fallback'])]:
            try:
                response = client.chat.completions.create(
                    model=model_name,
                    messages=[
                        {"role": "system", "content": "You are an expert in analyzing articles and identifying their most important key themes. For each article, extract 3-5 high-level, non-redundant themes that capture the main ideas, concepts, or trends. Each theme should be concise, human-readable, and useful for understanding the article's core message. Avoid generic or overly broad topics, and do not simply list keywords. Focus on the 'big ideas' that would be valuable for executive summaries or trend analysis. IMPORTANT: Return ONLY the themes as a JSON array of strings. Do not include any explanatory text, headers, or instructions in your response."},
                        {"role": "user", "content": prompt}
                    ],
                    max_tokens=self.config.get('llm.openrouter.max_tokens', 500),
                    temperature=self.config.get('llm.openrouter.temperature', 0.3)
                )
                
                themes_text = response.choices[0].message.content.strip()
                themes = self._parse_themes_response(themes_text)
                
                logger.info(f"✅ OpenRouter {model_type} model ({model_name}) successfully extracted themes")
                
                return {
                    'themes': themes,
                    'provider': 'openrouter',
                    'model': model_name,
                    'model_type': model_type
                }
                
            except Exception as e:
                # Check if it's a rate limit error and handle quietly
                error_str = str(e)
                if "rate limit" in error_str.lower() or "429" in error_str:
                    logger.debug(f"OpenRouter model {model_name} rate limited: {e}")
                else:
                    logger.debug(f"OpenRouter model {model_name} failed: {e}")
                continue
        
        # If all models fail, raise exception
        raise Exception("All OpenRouter models failed")
    
    def _extract_themes_keywords(self, content: str, title: str = "") -> Dict[str, Any]:
        """Extract themes using universal keyword analysis"""
        # Combine title and content
        full_text = f"{title} {content}".lower()
        
        # Universal theme categories that work across domains
        theme_keywords = {
            'technology and innovation': ['technology', 'digital', 'innovation', 'software', 'hardware', 'ai', 'machine learning', 'automation', 'platform', 'app', 'system'],
            'business and economy': ['business', 'economy', 'market', 'industry', 'company', 'corporate', 'financial', 'investment', 'trade', 'commerce', 'enterprise'],
            'health and wellness': ['health', 'medical', 'wellness', 'fitness', 'nutrition', 'treatment', 'care', 'medicine', 'therapy', 'prevention'],
            'education and learning': ['education', 'learning', 'training', 'school', 'university', 'course', 'study', 'academic', 'knowledge', 'skill'],
            'environment and sustainability': ['environment', 'sustainability', 'climate', 'green', 'eco', 'renewable', 'conservation', 'pollution', 'energy'],
            'social issues and community': ['social', 'community', 'society', 'people', 'population', 'culture', 'diversity', 'equality', 'justice', 'rights'],
            'politics and government': ['politics', 'government', 'policy', 'regulation', 'law', 'legislation', 'democracy', 'election', 'administration'],
            'science and research': ['science', 'research', 'study', 'experiment', 'discovery', 'analysis', 'data', 'evidence', 'theory', 'methodology'],
            'entertainment and media': ['entertainment', 'media', 'culture', 'art', 'music', 'film', 'television', 'content', 'creative', 'performance'],
            'lifestyle and personal development': ['lifestyle', 'personal', 'development', 'growth', 'self-improvement', 'happiness', 'well-being', 'motivation', 'success']
        }
        
        # Count keyword matches
        theme_scores = {}
        for theme, keywords in theme_keywords.items():
            score = sum(full_text.count(keyword) for keyword in keywords)
            if score > 0:
                theme_scores[theme] = score
        
        # If no universal themes found, use content-based extraction
        if not theme_scores:
            return self._extract_themes_from_content(content, title)
        
        # Get top 3-5 themes
        sorted_themes = sorted(theme_scores.items(), key=lambda x: x[1], reverse=True)
        themes = [theme for theme, score in sorted_themes[:5]]
        
        return {
            'themes': themes,
            'provider': 'universal_keyword_analysis',
            'model': 'domain_agnostic'
        }
    
    def _extract_themes_from_content(self, content: str, title: str = "") -> Dict[str, Any]:
        """Extract themes using content analysis when keywords don't match"""
        try:
            import nltk
            from nltk.corpus import stopwords
            from nltk.tokenize import word_tokenize
            from collections import Counter
            
            # Download required NLTK data (only once)
            try:
                nltk.data.find('tokenizers/punkt')
            except LookupError:
                nltk.download('punkt', quiet=True)
            
            try:
                nltk.data.find('corpora/stopwords')
            except LookupError:
                nltk.download('stopwords', quiet=True)
            
            # Combine title and content
            full_text = f"{title} {content}"
            
            # Tokenize and clean
            tokens = word_tokenize(full_text.lower())
            stop_words = set(stopwords.words('english'))
            
            # Filter out stopwords, punctuation, and short words
            filtered_tokens = [
                token for token in tokens 
                if token.isalnum() and len(token) > 3 and token not in stop_words
            ]
            
            # Get most common words
            word_freq = Counter(filtered_tokens)
            top_words = word_freq.most_common(10)
            
            # Create themes from top words and their context
            themes = []
            for word, count in top_words[:5]:
                # Find context around the word
                context = self._find_word_context(full_text, word)
                if context:
                    themes.append(context)
                else:
                    themes.append(f"{word} related topics")
            
            return {
                'themes': themes,
                'provider': 'content_analysis',
                'model': 'nltk_based'
            }
            
        except Exception as e:
            logger.warning(f"Content analysis failed: {e}")
            # Final fallback: simple word-based themes
            return self._extract_simple_themes(content, title)
    
    def _find_word_context(self, text: str, word: str) -> str:
        """Find context around a word to create meaningful themes"""
        try:
            # Find sentences containing the word
            sentences = text.split('.')
            for sentence in sentences:
                if word in sentence.lower():
                    # Clean and format the sentence
                    clean_sentence = sentence.strip()
                    if len(clean_sentence) > 10 and len(clean_sentence) < 100:
                        return clean_sentence[:80] + "..." if len(clean_sentence) > 80 else clean_sentence
            
            # If no good context found, create a theme from the word
            return f"discussions about {word}"
            
        except (ValueError, TypeError, AttributeError):
            return f"topics related to {word}"
    
    def _extract_simple_themes(self, content: str, title: str = "") -> Dict[str, Any]:
        """Simple fallback theme extraction"""
        # Extract key phrases using basic NLP
        words = content.lower().split()
        
        # Remove common words
        common_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'can', 'this', 'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they', 'me', 'him', 'her', 'us', 'them'}
        
        filtered_words = [word for word in words if word.isalnum() and word not in common_words and len(word) > 3]
        
        # Get most common words
        from collections import Counter
        word_freq = Counter(filtered_words)
        top_words = word_freq.most_common(5)
        
        # Create simple themes
        themes = [f"discussions about {word}" for word, count in top_words]
        
        return {
            'themes': themes,
            'provider': 'simple_analysis',
            'model': 'basic_nlp'
        }
    
    def _parse_themes_response(self, response_text: str) -> List[str]:
        """Parse the LLM response and extract only valid theme lines"""
        import re
        try:
            # Try to parse as JSON array first
            import json
            themes = json.loads(response_text)
            if isinstance(themes, list):
                # Filter out non-theme lines
                themes = [t for t in themes if self._is_valid_theme_line(t)]
                return themes[:5]
        except (json.JSONDecodeError, ValueError):
            pass
        
        # Fallback: parse as plain text, line by line
        lines = response_text.splitlines()
        themes = []
        for line in lines:
            line = line.strip()
            # Remove bullet points, numbers, etc.
            line = re.sub(r'^[\d\-•\*\.\s]+', '', line)
            # Filter out lines that are instructions, headers, or too short
            if self._is_valid_theme_line(line):
                themes.append(line)
        return themes[:5]

    def _is_valid_theme_line(self, line: str) -> bool:
        """Return True if the line looks like a real theme, not a header/instruction"""
        if not line or len(line) < 5:
            return False
        lowered = line.lower()
        # Filter out common LLM response headers/instructions
        bad_starts = [
            'here are', 'extracted theme', 'the main theme', 'themes:', 'theme:',
            'these are', 'key theme', 'main theme', 'as an ai', 'as a language',
            'the following', 'below are', 'list of', 'summary:', 'summary of',
            'in summary', 'in conclusion', 'conclusion:', 'overall', 'overall theme',
            'the article', 'article theme', 'article summary', 'the text', 'the content'
        ]
        for bad in bad_starts:
            if lowered.startswith(bad):
                return False
        # Filter out lines that are just instructions or too generic
        if 'extract' in lowered or 'instruction' in lowered or 'provide' in lowered:
            return False
        # Filter out lines that are just a number or bullet
        if re.match(r'^[\d\-•\*\.\s]+$', line):
            return False
        return True

class ResultExporter:
    """Exports analysis results in various formats"""
    
    def __init__(self, config: ConfigManager):
        self.config = config
    
    def export_results(self, analysis_result: AnalysisResult):
        """Export results in configured formats"""
        formats = self.config.get('output.formats', ['json'])
        
        for format_type in formats:
            if format_type == 'json':
                self._export_json(analysis_result)
            elif format_type == 'csv':
                self._export_csv(analysis_result)
            elif format_type == 'pptx':
                self._export_pptx(analysis_result)
    
    def _export_json(self, analysis_result: AnalysisResult):
        """Export results as JSON"""
        filename = self.config.get('output.json.filename', 'theme_analysis_report.json')
        
        # Convert to dict
        result_dict = {
            'analysis_date': analysis_result.analysis_date,
            'total_articles': analysis_result.total_articles,
            'summary_stats': analysis_result.summary_stats,
            'theme_analysis': analysis_result.theme_analysis,
            'articles': []
        }
        
        # Add articles
        for article in analysis_result.articles:
            article_dict = asdict(article)
            if not self.config.get('output.json.include_raw_content', False):
                article_dict['content'] = article_dict['content'][:500] + "..." if len(article_dict['content']) > 500 else article_dict['content']
            result_dict['articles'].append(article_dict)
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(result_dict, f, indent=2, ensure_ascii=False)
        
        logger.info(f"✅ JSON report saved to {filename}")
    
    def _export_csv(self, analysis_result: AnalysisResult):
        """Export results as CSV"""
        filename = self.config.get('output.csv.filename', 'theme_analysis_report.csv')
        
        rows = []
        for article in analysis_result.articles:
            # Format themes as a clean list, separated by semicolons
            themes_text = ''
            if article.themes:
                # Clean and format themes
                clean_themes = []
                for theme in article.themes:
                    # Remove any JSON artifacts or extra formatting
                    clean_theme = theme.strip().strip('"[]').strip()
                    if clean_theme and len(clean_theme) > 2:
                        clean_themes.append(clean_theme)
                themes_text = '; '.join(clean_themes)
            
            # Clean category text
            category_text = ''
            if article.category:
                # Remove excessive whitespace and newlines
                category_text = re.sub(r'\s+', ' ', article.category.strip())
                if len(category_text) > 100:  # Truncate very long categories
                    category_text = category_text[:100] + '...'
            
            # Clean author text
            author_text = ''
            if article.author:
                author_text = re.sub(r'\s+', ' ', article.author.strip())
            
            # Clean publish date text
            date_text = ''
            if article.publish_date:
                date_text = re.sub(r'\s+', ' ', article.publish_date.strip())
            
            row = {
                'title': article.title.strip() if article.title else '',
                'url': article.url,
                'themes': themes_text,
                'word_count': article.word_count or 0,
                'category': category_text,
                'author': author_text,
                'publish_date': date_text
            }
            rows.append(row)
        
        df = pd.DataFrame(rows)
        df.to_csv(filename, index=False, encoding='utf-8')
        
        logger.info(f"✅ CSV report saved to {filename}")
    
    def _export_pptx(self, analysis_result: AnalysisResult):
        """Export results as PowerPoint"""
        try:
            from pptx import Presentation
            from pptx.util import Inches
        except ImportError:
            logger.warning("⚠️  python-pptx not available, skipping PowerPoint export")
            return
        
        filename = self.config.get('output.pptx.filename', 'theme_analysis_presentation.pptx')
        
        # Create presentation
        prs = Presentation()
        
        # Title slide
        title_slide = prs.slides.add_slide(prs.slide_layouts[0])
        title_slide.shapes.title.text = "Theme Analysis Report"
        title_slide.placeholders[1].text = f"Analysis Date: {analysis_result.analysis_date}\nTotal Articles: {analysis_result.total_articles}"
        
        # Summary slide
        summary_slide = prs.slides.add_slide(prs.slide_layouts[1])
        summary_slide.shapes.title.text = "Summary Statistics"
        
        summary_text = f"""
        • Total Articles Analyzed: {analysis_result.summary_stats.get('total_articles', 0)}
        • Total Words: {analysis_result.summary_stats.get('total_words', 0):,}
        • Average Words per Article: {analysis_result.summary_stats.get('avg_words_per_article', 0):.1f}
        """
        summary_slide.placeholders[1].text = summary_text
        
        # Themes slide
        themes_slide = prs.slides.add_slide(prs.slide_layouts[1])
        themes_slide.shapes.title.text = "Top Themes"
        
        top_themes = analysis_result.theme_analysis.get('top_themes', [])
        themes_text = "\n".join([f"• {theme}: {count} articles" for theme, count in top_themes[:10]])
        themes_slide.placeholders[1].text = themes_text
        
        prs.save(filename)
        logger.info(f"✅ PowerPoint presentation saved to {filename}")

class ThemeExtractionSystem:
    """Main theme extraction system"""
    
    def __init__(self, config_path: str = "config.yaml"):
        self.config = ConfigManager(config_path)
        self.url_collector = URLCollector(self.config)
        self.content_extractor = ContentExtractor(self.config)
        self.theme_analyzer = ThemeAnalyzer(self.config)
        self.result_exporter = ResultExporter(self.config)
        
        # Initialize advanced analytics if available
        if ADVANCED_ANALYTICS_AVAILABLE:
            self.advanced_analytics = AdvancedAnalytics(self.config)
            logger.info("✅ Advanced analytics initialized")
        else:
            self.advanced_analytics = None
        
        # Initialize advanced clustering if available
        if ADVANCED_CLUSTERING_AVAILABLE:
            self.advanced_clustering = AdvancedContentClustering(self.config.config)
            logger.info("✅ Advanced clustering initialized")
        else:
            self.advanced_clustering = None
    
    def analyze_website(self, max_articles: int = None) -> AnalysisResult:
        """Main analysis pipeline"""
        logger.info("🚀 Starting theme extraction analysis")
        
        # Show analysis overview
        base_url = self.config.get('target_website.base_url')
        max_articles = max_articles or self.config.get('target_website.max_articles', 50)
        
        print("\n" + "=" * 70)
        print("🚀 STARTING THEME EXTRACTION ANALYSIS")
        print("=" * 70)
        print(f"🌐 Target Website: {base_url}")
        print(f"📊 Max Articles: {max_articles}")
        print(f"🔄 Request Delay: {self.config.get('target_website.request_delay', 1.0)}s")
        print(f"⏱️  Timeout: {self.config.get('target_website.timeout', 10)}s")
        
        # Show LLM provider status
        llm_provider = self.config.get('llm.preferred_provider', 'universal')
        print(f"🤖 LLM Provider: {llm_provider}")
        
        print("\n📋 Analysis will proceed in the following steps:")
        print("   1. 🔍 Collect and validate article URLs")
        print("   2. 📖 Scrape article content")
        print("   3. 🧠 Extract themes using LLM")
        print("   4. 📊 Generate analysis reports")
        print("=" * 70)
        
        # Step 1: Collect URLs
        urls = self.url_collector.collect_urls(max_articles)
        if not urls:
            logger.error("❌ No URLs found to analyze")
            return None
        
        # Step 2: Extract content
        print(f"\n📖 Starting content extraction from {len(urls)} articles...")
        print("=" * 60)
        
        articles = []
        for i, url in enumerate(urls, 1):
            logger.debug(f"📖 Scraping article {i}/{len(urls)}: {url}")
            article = self.content_extractor.extract_article(url)
            
            if article:
                articles.append(article)
                self._show_scraping_progress(i, len(urls), url, article.title, success=True)
                logger.debug(f"✅ Successfully scraped: {article.title[:50]}...")
            else:
                self._show_scraping_progress(i, len(urls), url, success=False)
                logger.debug(f"❌ Failed to scrape: {url}")
            
            # Respect request delay
            time.sleep(self.config.get('target_website.request_delay', 1.0))
        
        print(f"\n🎉 Scraping complete! Successfully scraped {len(articles)}/{len(urls)} articles")
        
        if len(articles) == 0:
            logger.error("❌ No articles were successfully scraped")
            return None
        elif len(articles) < len(urls):
            failed_count = len(urls) - len(articles)
            print(f"⚠️  {failed_count} articles failed to scrape (check logs for details)")
        
        # Step 3: Extract themes
        print(f"\n🧠 Starting theme extraction from {len(articles)} articles...")
        print("=" * 60)
        
        for i, article in enumerate(articles, 1):
            logger.debug(f"📊 Analyzing article {i}/{len(articles)}: {article.title[:50]}...")
            theme_result = self.theme_analyzer.extract_themes(article.content, article.title)
            
            if theme_result:
                article.themes = theme_result['themes']
                self._show_theme_extraction_progress(i, len(articles), article.title, article.themes)
            else:
                article.themes = []
                self._show_theme_extraction_progress(i, len(articles), article.title, None)
        
        logger.info("✅ Analysis complete!")
        
        # Show brief theme preview
        self._show_theme_preview(articles)
        
        # Step 4: Generate summary statistics
        summary_stats = self._calculate_summary_stats(articles)
        theme_analysis = self._analyze_themes(articles)
        
        # Step 5: Perform advanced analytics (if available)
        advanced_results = {}
        if self.advanced_analytics:
            logger.info("🔬 Performing advanced analytics...")
            # Convert articles to dict format for advanced analytics
            articles_dict = [asdict(article) for article in articles]
            advanced_results = self.advanced_analytics.analyze_themes_advanced(articles_dict)
            logger.info("✅ Advanced analytics complete!")
        
        # Step 6: Perform hierarchical clustering analysis (if available)
        clustering_results = {}
        clustering_files = {}
        if self.advanced_clustering:
            logger.info("🧠 Performing hierarchical clustering analysis...")
            # Convert articles to dict format for advanced clustering
            articles_dict = [asdict(article) for article in articles]
            clustering_results = self.advanced_clustering.run_comprehensive_analysis(articles_dict)
            
            # Save clustering results and visualizations to current directory
            clustering_files = self.advanced_clustering.save_results(clustering_results, ".")
            logger.info("✅ Hierarchical clustering complete!")
        
        # Step 7: Create analysis result
        analysis_result = AnalysisResult(
            analysis_date=datetime.now().isoformat(),
            total_articles=len(articles),
            articles=articles,
            summary_stats=summary_stats,
            theme_analysis=theme_analysis
        )
        
        # Add advanced results to analysis result
        if advanced_results:
            analysis_result.advanced_analytics = advanced_results
        
        # Add clustering results to analysis result
        if clustering_results:
            analysis_result.advanced_analytics = analysis_result.advanced_analytics or {}
            analysis_result.advanced_analytics['clustering'] = clustering_results
            analysis_result.advanced_analytics['clustering_files'] = clustering_files
        
        # Step 8: Export results
        self.result_exporter.export_results(analysis_result)
        
        return analysis_result
    
    def _calculate_summary_stats(self, articles: List[Article]) -> Dict[str, Any]:
        """Calculate summary statistics"""
        total_words = sum(article.word_count or 0 for article in articles)
        avg_words = total_words / len(articles) if articles else 0
        
        return {
            'total_articles': len(articles),
            'total_words': total_words,
            'avg_words_per_article': avg_words,
        }
    
    def _analyze_themes(self, articles: List[Article]) -> Dict[str, Any]:
        """Analyze theme patterns"""
        all_themes = []
        for article in articles:
            if article.themes:
                all_themes.extend(article.themes)
        
        theme_counts = Counter(all_themes)
        top_themes = theme_counts.most_common(10)
        
        return {
            'total_unique_themes': len(theme_counts),
            'top_themes': top_themes,
            'theme_distribution': dict(theme_counts)
        }
    
    def print_summary(self, analysis_result: AnalysisResult):
        """Print analysis summary"""
        print("=" * 60)
        print("🎯 THEME EXTRACTION ANALYSIS SUMMARY")
        print("=" * 60)
        print(f"📊 Total Articles Analyzed: {analysis_result.total_articles}")
        print(f"📝 Total Words: {analysis_result.summary_stats['total_words']:,}")
        print(f"📖 Average Words per Article: {analysis_result.summary_stats['avg_words_per_article']:.1f}")
        
        print("\n🎯 Top 5 Themes Found:")
        for theme, count in analysis_result.theme_analysis['top_themes'][:5]:
            print(f"   • {theme}: {count} articles")
        
        # Display advanced analytics results
        if analysis_result.advanced_analytics:
            print("\n🔬 ADVANCED ANALYTICS RESULTS:")
            print("-" * 40)
            
            # Show clustering results
            clustering = analysis_result.advanced_analytics.get('clustering', {})
            if clustering:
                print("\n🧠 HIERARCHICAL CLUSTERING ANALYSIS:")
                print("-" * 40)
                
                # Hierarchical clustering
                if 'hierarchical' in clustering.get('clustering', {}):
                    hier_data = clustering['clustering']['hierarchical']
                    print(f"🌳 Hierarchical Clustering:")
                    print(f"   • Silhouette Score: {hier_data['silhouette_score']:.3f}")
                    print(f"   • Optimal Clusters: {hier_data['optimal_clusters']}")
                    print(f"   • Why Hierarchical? Interpretable dendrogram, no assumptions about cluster shape")
                    print(f"   • Perfect for text data analysis and content organization")
                
                # Show clustering visualization files
                clustering_files = analysis_result.advanced_analytics.get('clustering_files', {})
                if clustering_files:
                    print(f"🎨 Advanced Clustering Visualizations:")
                    for viz_type, filename in clustering_files.items():
                        if filename and viz_type != 'comprehensive_results' and viz_type != 'knowledge_graph' and viz_type != 'embeddings' and viz_type != 'executive_summary':
                            print(f"   • {viz_type}: {filename}")
            
            # Show existing advanced analytics
            existing_analytics = {k: v for k, v in analysis_result.advanced_analytics.items() if k != 'clustering'}
            if existing_analytics:
                # Show clustering results
                clustering = existing_analytics.get('clustering', {})
                if 'kmeans' in clustering and 'clusters' in clustering['kmeans']:
                    print(f"📊 Theme Clusters: {len(clustering['kmeans']['clusters'])} clusters identified")
                    for cluster_name, themes in clustering['kmeans']['clusters'].items():
                        print(f"   • {cluster_name}: {len(themes)} themes")
                
                # Show visualizations created
                visualizations = existing_analytics.get('visualizations', {})
                if visualizations:
                    print(f"🎨 Visualizations Created:")
                    for viz_type, filename in visualizations.items():
                        if filename:
                            print(f"   • {viz_type}: {filename}")
                
                # Show executive summary
                if 'summary_filename' in existing_analytics:
                    print(f"📝 Executive Summary: {existing_analytics['summary_filename']}")
        
        print("=" * 60)

    def print_detailed_themes(self, analysis_result: AnalysisResult):
        """Print detailed themes extracted from articles"""
        print("\n" + "=" * 80)
        print("🎯 DETAILED THEME EXTRACTION RESULTS")
        print("=" * 80)
        
        # Overall theme summary
        print(f"\n📊 OVERALL THEME SUMMARY:")
        print("-" * 50)
        print(f"📄 Total Articles Analyzed: {analysis_result.total_articles}")
        
        # Display all themes found with their frequencies
        theme_counts = {}
        articles_with_themes = 0
        
        for article in analysis_result.articles:
            if article.themes:
                articles_with_themes += 1
                for theme in article.themes:
                    theme_counts[theme] = theme_counts.get(theme, 0) + 1
        
        print(f"📝 Articles with Themes: {articles_with_themes}")
        print(f"🏷️  Unique Themes Found: {len(theme_counts)}")
        
        # Show all themes sorted by frequency
        if theme_counts:
            sorted_themes = sorted(theme_counts.items(), key=lambda x: x[1], reverse=True)
            print(f"\n🎯 ALL THEMES RANKED BY FREQUENCY:")
            print("-" * 50)
            for i, (theme, count) in enumerate(sorted_themes, 1):
                percentage = (count / articles_with_themes) * 100 if articles_with_themes > 0 else 0
                print(f"   {i:2d}. {theme} ({count} articles, {percentage:.1f}%)")
        
        # Display themes per article
        print(f"\n📋 THEMES BY ARTICLE:")
        print("-" * 50)
        
        for i, article in enumerate(analysis_result.articles, 1):
            # Truncate long titles
            title = article.title[:60] + "..." if len(article.title) > 60 else article.title
            print(f"\n📄 Article {i}: {title}")
            
            if article.themes:
                print(f"   🏷️  Themes: {', '.join(article.themes)}")
            else:
                print(f"   ⚠️  No themes extracted")
            
            # Show word count if available
            if article.word_count:
                print(f"   📊 Word Count: {article.word_count:,}")
        
        print("\n" + "=" * 80)

    def _show_theme_preview(self, articles: List[Article]):
        """Show a brief preview of themes extracted during analysis"""
        print("\n" + "=" * 60)
        print("🎯 THEME EXTRACTION PREVIEW")
        print("=" * 60)
        
        articles_with_themes = [article for article in articles if article.themes]
        
        if not articles_with_themes:
            print("⚠️  No themes were extracted from any articles")
            print("💡 This might indicate:")
            print("   • Articles are too short or lack substantial content")
            print("   • LLM provider is not available")
            print("   • Content filtering excluded most articles")
            return
        
        print(f"📊 Successfully extracted themes from {len(articles_with_themes)}/{len(articles)} articles")
        
        # Show first few articles with themes as preview
        preview_count = min(5, len(articles_with_themes))
        print(f"\n🔍 PREVIEW - First {preview_count} articles with themes:")
        print("-" * 50)
        
        for i, article in enumerate(articles_with_themes[:preview_count], 1):
            title = article.title[:50] + "..." if len(article.title) > 50 else article.title
            themes_str = ", ".join(article.themes) if article.themes else "No themes"
            print(f"{i}. {title}")
            print(f"   🏷️  {themes_str}")
        
        if len(articles_with_themes) > preview_count:
            remaining = len(articles_with_themes) - preview_count
            print(f"\n... and {remaining} more articles with themes")
        
        print("\n💡 Full detailed theme analysis will be shown after processing completes")
        print("=" * 60)

    def _show_scraping_progress(self, current: int, total: int, url: str, article_title: str = None, success: bool = True):
        """Show real-time scraping progress updates"""
        progress_percentage = (current / total) * 100
        progress_bar_length = 30
        filled_length = int(progress_bar_length * current // total)
        bar = '█' * filled_length + '░' * (progress_bar_length - filled_length)
        
        # Status indicator
        status = "✅" if success else "❌"
        
        # Truncate URL for display
        display_url = url if len(url) <= 50 else url[:47] + "..."
        
        print(f"\r📖 Scraping Progress: [{bar}] {progress_percentage:.1f}% ({current}/{total})", end="")
        
        if current % 5 == 0 or current == total:  # Show details every 5 articles or at the end
            print(f"\n   {status} Article {current}: {display_url}")
            if article_title and success:
                title_display = article_title[:60] + "..." if len(article_title) > 60 else article_title
                print(f"   📄 Title: {title_display}")
        
        if current == total:
            print()  # Final newline

    def _show_theme_extraction_progress(self, current: int, total: int, article_title: str, themes: List[str] = None):
        """Show real-time theme extraction progress updates"""
        progress_percentage = (current / total) * 100
        progress_bar_length = 30
        filled_length = int(progress_bar_length * current // total)
        bar = '█' * filled_length + '░' * (progress_bar_length - filled_length)
        
        print(f"\r🧠 Theme Analysis: [{bar}] {progress_percentage:.1f}% ({current}/{total})", end="")
        
        if current % 3 == 0 or current == total:  # Show details every 3 articles or at the end
            title_display = article_title[:50] + "..." if len(article_title) > 50 else article_title
            print(f"\n   📄 Article {current}: {title_display}")
            if themes:
                themes_display = ", ".join(themes[:3])  # Show first 3 themes
                if len(themes) > 3:
                    themes_display += f" (+{len(themes)-3} more)"
                print(f"   🏷️  Themes: {themes_display}")
            else:
                print(f"   ⚠️  No themes extracted")
        
        if current == total:
            print()  # Final newline

def main():
    """Main entry point"""
    print("🌐 Generalized Theme Extraction System")
    print("=" * 50)
    
    # Get user input
    config_path = input("📄 Config file path (default: config.yaml): ").strip() or "config.yaml"
    max_articles = input("📄 Number of articles to analyze (default: 20): ").strip()
    max_articles = int(max_articles) if max_articles.isdigit() else 20
    
    # Initialize system
    system = ThemeExtractionSystem(config_path)
    
    # Run analysis
    result = system.analyze_website(max_articles)
    
    if result:
        system.print_summary(result)
        system.print_detailed_themes(result)
        print(f"✅ Analysis complete! Reports saved to configured output files")
    else:
        print("❌ Analysis failed")

if __name__ == "__main__":
    main() 