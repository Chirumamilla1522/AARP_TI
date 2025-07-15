#!/usr/bin/env python3
"""
Command-line interface for the Generalized Theme Extraction System

Usage:
    python run_theme_analysis.py
    python run_theme_analysis.py --config healthline_config.yaml
    python run_theme_analysis.py --url https://example.com --articles 10
"""

import argparse
import sys
import os
import logging
from pathlib import Path
from theme_extractor import ThemeExtractionSystem, ConfigManager
import yaml

# Load environment variables
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

def create_config_from_args(args):
    """Create a configuration from command line arguments"""
    config = {
        'target_website': {
            'base_url': args.url,
            'max_articles': args.articles if args.articles is not None else 50,  # Default article limit
            'request_delay': args.delay,
            'timeout': args.timeout,
            'restrict_to_section': getattr(args, 'restrict_to_section', False),
            'url_patterns': {
                'include': args.include_patterns or [],
                'exclude': args.exclude_patterns or []
            }
        },
        'content_extraction': {
            'selectors': {
                'title': args.title_selectors or ['h1', 'title'],
                'content': args.content_selectors or ['article', '.content', 'main'],
                'author': args.author_selectors or ['.author', '.byline'],
                'publish_date': args.date_selectors or ['.date', 'time'],
                'category': args.category_selectors or ['.category', '.section']
            },
            'cleaning': {
                'remove_ads': True,
                'remove_navigation': True,
                'min_content_length': args.min_length,
                'max_content_length': args.max_length
            }
        },
        'llm': {
            'preferred_provider': args.llm_provider,
            'api_keys': {
                'gemini': os.getenv('GEMINI_API_KEY', ''),
                'openai': os.getenv('OPENAI_API_KEY', ''),
                'openrouter': os.getenv('OPENROUTER_API_KEY', '')
            },
            'gemini': {
                'max_tokens': 500,
                'model': 'gemini-2.0-flash-exp',
                'temperature': 0.3
            },
            'openai': {
                'max_tokens': 500,
                'model': 'gpt-3.5-turbo',
                'temperature': 0.3
            },
            'openrouter': {
                'max_tokens': 500,
                'temperature': 0.3,
                'models': {
                    'primary': 'meta-llama/llama-3.3-70b-instruct:free',
                    'fallback': 'mistralai/mistral-7b-instruct'
                }
            },
            'prompts': {
                'theme_extraction': '''Analyze the following article and extract 3-5 high-level themes that capture the main concepts and ideas.

Article Title: {title}

Article Content: {content}

Instructions:
- Extract 3-5 themes that are conceptual and semantic, not just topical
- Each theme should be 6-15 words and human-readable
- Focus on the "big ideas" and underlying concepts
- Themes should be useful for trend analysis and executive briefings
- Avoid repetitive or overly specific themes

IMPORTANT: Return ONLY the themes as a JSON array of strings. Do not include any explanatory text, headers, or instructions in your response.

Example format:
["theme 1", "theme 2", "theme 3"]'''
            }
        },
        'output': {
            'formats': args.output_formats
        }
    }
    
    return config

def main():
    """Main command-line interface"""
    parser = argparse.ArgumentParser(
        description="Generalized LLM-Based Theme Extraction System with Interactive Website Selection",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run with interactive website selection (recommended)
  python run_theme_analysis.py

  # Run with specific website URL (scrape all articles)
  python run_theme_analysis.py --url https://www.bbc.com/news/

  # Run with custom configuration file
  python run_theme_analysis.py --config my_website_config.yaml

  # Run with custom selectors and article limit
  python run_theme_analysis.py --url https://blog.example.com \\
    --title-selectors "h1,.post-title" \\
    --content-selectors "article,.post-content" \\
    --articles 50

  # Restrict to specific section only
  python run_theme_analysis.py --url https://www.aarp.org/health/ \\
    --restrict-to-section --articles 25
        """
    )
    
    # Configuration options
    parser.add_argument(
        '--config', '-c',
        type=str,
        default='config.yaml',
        help='Configuration file path (default: config.yaml)'
    )
    
    # Target website options
    parser.add_argument(
        '--url', '-u',
        type=str,
        help='Target website URL (if not provided, interactive selection will prompt for URL)'
    )
    parser.add_argument(
        '--articles', '-a',
        type=int,
        default=None,
        help='Maximum number of articles to analyze (default: 50)'
    )
    parser.add_argument(
        '--restrict-to-section',
        action='store_true',
        default=False,
        help='Restrict scraping to the same URL path/section only'
    )
    parser.add_argument(
        '--delay',
        type=float,
        default=1.0,
        help='Delay between requests in seconds (default: 1.0)'
    )
    parser.add_argument(
        '--timeout',
        type=int,
        default=10,
        help='Request timeout in seconds (default: 10)'
    )
    
    # URL pattern options
    parser.add_argument(
        '--include-patterns',
        nargs='+',
        help='URL patterns to include (regex)'
    )
    parser.add_argument(
        '--exclude-patterns',
        nargs='+',
        help='URL patterns to exclude (regex)'
    )
    
    # Content extraction options
    parser.add_argument(
        '--title-selectors',
        nargs='+',
        help='CSS selectors for article titles'
    )
    parser.add_argument(
        '--content-selectors',
        nargs='+',
        help='CSS selectors for article content'
    )
    parser.add_argument(
        '--author-selectors',
        nargs='+',
        help='CSS selectors for article authors'
    )
    parser.add_argument(
        '--date-selectors',
        nargs='+',
        help='CSS selectors for publish dates'
    )
    parser.add_argument(
        '--category-selectors',
        nargs='+',
        help='CSS selectors for article categories'
    )
    parser.add_argument(
        '--min-length',
        type=int,
        default=100,
        help='Minimum content length in words (default: 100)'
    )
    parser.add_argument(
        '--max-length',
        type=int,
        default=10000,
        help='Maximum content length in words (default: 10000)'
    )
    
    # LLM options
    parser.add_argument(
        '--llm-provider',
        choices=['auto', 'openai', 'gemini', 'huggingface'],
        default='auto',
        help='Preferred LLM provider (default: auto)'
    )
    
    # Output options
    parser.add_argument(
        '--output-formats',
        nargs='+',
        choices=['json', 'csv', 'pptx'],
        default=['json'],
        help='Output formats (default: json)'
    )
    
    # Other options
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose logging'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Show configuration without running analysis'
    )
    
    args = parser.parse_args()
    
    # Set up logging
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    print("🌐 Generalized Theme Extraction System")
    print("=" * 50)
    
    # Always ask for website URL input
    if not args.url:
        print("🌐 Target Website Selection")
        print("-" * 30)
        print("Please enter a target website URL to analyze:")
        print("💡 Examples:")
        print("   • https://www.bbc.com/news/")
        print("   • https://www.techcrunch.com/")
        print("   • https://www.reuters.com/")
        print("   • https://www.cnn.com/")
        print("   • https://www.nytimes.com/")
        print("   • https://www.theguardian.com/")
        print("   • https://www.wired.com/")
        print("   • https://www.medium.com/")
        print("   • https://blog.example.com/")
        print()
        
        while True:
            user_input = input("🌐 Target website URL: ").strip()
            
            if user_input:
                # Basic URL validation
                if user_input.startswith(('http://', 'https://')):
                    args.url = user_input
                    print(f"✅ Using website: {args.url}")
                    
                    # Ask about link scope
                    print("\n🔗 Link Scope Selection")
                    print("-" * 30)
                    print("How should the system handle links found on this page?")
                    print("1. 📍 Stay within this section only")
                    print("   - Only follow links that start with the same URL path")
                    print("   - Example: If analyzing https://www.aarp.org/health/,")
                    print("     only follow links like https://www.aarp.org/health/...")
                    print("2. 🌐 Explore entire website")
                    print("   - Follow any links found on the same domain")
                    print("   - Example: From https://www.aarp.org/health/, also follow")
                    print("     https://www.aarp.org/money/, https://www.aarp.org/travel/, etc.")
                    print()
                    
                    while True:
                        scope_choice = input("Enter your choice (1 or 2): ").strip()
                        if scope_choice == "1":
                            args.restrict_to_section = True
                            print("✅ Will stay within the specific section")
                            break
                        elif scope_choice == "2":
                            args.restrict_to_section = False
                            print("✅ Will explore the entire website")
                            break
                        else:
                            print("❌ Please enter 1 or 2")
                    
                    break
                else:
                    print("❌ Please enter a valid URL starting with http:// or https://")
                    print("   Example: https://www.example.com/")
            else:
                print("❌ Please enter a website URL to continue")
        
        print()
    else:
        # Set default for command-line usage
        if not hasattr(args, 'restrict_to_section'):
            args.restrict_to_section = False
    
    try:
        # Determine configuration source
        if args.url:
            # Use command-line arguments
            print(f"📄 Creating configuration from command-line arguments...")
            config_dict = create_config_from_args(args)
            
            # Save temporary config
            temp_config_path = 'temp_config.yaml'
            with open(temp_config_path, 'w') as f:
                yaml.dump(config_dict, f)
            
            config_path = temp_config_path
            print(f"✅ Configuration created: {config_path}")
        else:
            # Use config file
            config_path = args.config
            if not os.path.exists(config_path):
                print(f"❌ Configuration file not found: {config_path}")
                print("💡 Use --url to specify a target website or create a config file")
                return 1
            
            print(f"📄 Using configuration file: {config_path}")
        
        # Show configuration in dry-run mode
        if args.dry_run:
            print("\n📋 Configuration Preview:")
            print("-" * 30)
            
            config = ConfigManager(config_path)
            if args.url:
                print(f"Target URL: {args.url}")
            else:
                print(f"Target URL: {config.get('target_website.base_url')}")
            
            articles_display = "Unlimited (all available)" if args.articles is None else str(args.articles)
            print(f"Max Articles: {articles_display}")
            print(f"LLM Provider: {args.llm_provider}")
            print(f"Output Formats: {args.output_formats}")
            
            if args.title_selectors:
                print(f"Title Selectors: {args.title_selectors}")
            if args.content_selectors:
                print(f"Content Selectors: {args.content_selectors}")
            
            print("\n✅ Configuration preview complete")
            return 0
        
        # Initialize system
        print(f"🚀 Initializing theme extraction system...")
        system = ThemeExtractionSystem(config_path)
        
        # Run analysis
        articles_limit = 50
        articles_display = "50" if args.articles is None else str(args.articles)
        print(f"📊 Starting analysis (max articles: {articles_display})...")
        result = system.analyze_website(max_articles=articles_limit)
        
        if result:
            # Print summary
            system.print_summary(result)
            
            # Print detailed themes extracted
            system.print_detailed_themes(result)
            
            # Show output files
            print("\n📁 Output Files Generated:")
            print("-" * 30)
            
            config = ConfigManager(config_path)
            output_formats = config.get('output.formats', ['json'])
            
            for format_type in output_formats:
                if format_type == 'json':
                    filename = config.get('output.json.filename', 'theme_analysis_report.json')
                    if os.path.exists(filename):
                        print(f"✅ JSON: {filename}")
                
                elif format_type == 'csv':
                    filename = config.get('output.csv.filename', 'theme_analysis_report.csv')
                    if os.path.exists(filename):
                        print(f"✅ CSV: {filename}")
                
                elif format_type == 'pptx':
                    filename = config.get('output.pptx.filename', 'theme_analysis_presentation.pptx')
                    if os.path.exists(filename):
                        print(f"✅ PowerPoint: {filename}")
            
            print(f"\n🎉 Analysis complete! Processed {result.total_articles} articles successfully")
            
            # Clean up temporary config
            if args.url and os.path.exists('temp_config.yaml'):
                os.remove('temp_config.yaml')
            
            return 0
        else:
            print("❌ Analysis failed")
            return 1
            
    except KeyboardInterrupt:
        print("\n⚠️  Analysis interrupted by user")
        return 1
    except Exception as e:
        print(f"❌ Error: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main()) 