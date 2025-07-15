# Theme Extraction System

A powerful, AI-driven system for extracting key themes from any website's articles using advanced web scraping and multiple LLM providers.

## 🎯 Overview

This system automatically scrapes articles from any website and uses Large Language Models (LLMs) to extract meaningful themes. It features intelligent content filtering, multi-provider LLM support, advanced analytics, and comprehensive reporting capabilities.

## ✨ Key Features

### 🌐 Web Scraping

- **Works with any website** - No domain-specific limitations
- **Smart content filtering** - Automatically excludes non-article pages (login, terms, navigation, etc.)
- **Configurable scraping** - Adapts to different website structures
- **Real-time progress tracking** - Visual progress bars and status updates

### 🤖 Multi-LLM Support

- **OpenAI GPT** - High-quality theme extraction (preferred)
- **Google Gemini** - Fast and accurate analysis (fallback)
- **OpenRouter** - Access to open-source models (LLaMA, Mistral)
- **Universal Fallback** - Keyword-based analysis when LLMs are unavailable

### 📊 Advanced Analytics

- **Hierarchical Clustering** - Groups similar articles by themes
- **Theme Network Analysis** - Visualizes relationships between themes
- **Word Cloud Generation** - Visual representation of key terms
- **Statistical Analysis** - Comprehensive theme frequency and distribution

### 📈 Comprehensive Reporting

- **Multiple Output Formats** - JSON, CSV, and PowerPoint presentations
- **Executive Summaries** - AI-generated insights and recommendations
- **Interactive Visualizations** - Charts, graphs, and network diagrams
- **Detailed Analysis Reports** - Complete breakdown of findings

## 🚀 Quick Start

### 1. Installation

```bash
# Clone or download the project
cd AARP

# Install dependencies
pip install -r requirements.txt
```

### 2. Basic Usage

#### Option A: Interactive Mode (Recommended)

```bash
python run_theme_analysis.py
```

The system will prompt you for a website URL and configuration options.

#### Option B: Command Line

```bash
# Analyze a specific website
python run_theme_analysis.py --url https://www.example.com

# Specify number of articles
python run_theme_analysis.py --url https://www.bbc.com/news --articles 25

# Restrict to specific section only
python run_theme_analysis.py --url https://www.aarp.org/health/ --restrict-to-section

# Use custom configuration
python run_theme_analysis.py --config my_config.yaml
```

### 3. API Keys Setup (Optional)

For enhanced LLM-powered theme extraction:

#### Interactive Setup

```bash
python setup_api_keys.py
```

#### Manual Setup

Create a `.env` file or edit `config.yaml`:

```env
OPENAI_API_KEY=your_openai_key_here
GEMINI_API_KEY=your_gemini_key_here
OPENROUTER_API_KEY=your_openrouter_key_here
```

## 📋 System Requirements

- **Python 3.8+**
- **Internet connection** for web scraping
- **API keys** for LLM providers (optional - system works without them)

## 🔧 Configuration

The system is highly configurable through `config.yaml`:

### Website Settings

```yaml
target_website:
  base_url: "" # Set by user input
  max_articles: 50 # Number of articles to analyze
  request_delay: 1.0 # Delay between requests
  timeout: 10 # Request timeout
  restrict_to_section: false # Stay within same URL path/section
```

### Content Filtering

```yaml
article_filtering:
  validate_content: true # Enable content validation
  min_content_length: 200 # Minimum article length
  max_navigation_ratio: 0.5 # Filter out navigation-heavy pages
```

### LLM Configuration

```yaml
llm:
  preferred_provider: "auto" # auto, openai, gemini, openrouter
  api_keys:
    openai: "your_key_here"
    gemini: "your_key_here"
    openrouter: "your_key_here"
```

## 📊 Output Examples

### Theme Analysis Report

```json
{
  "analysis_date": "2024-01-15T10:30:00",
  "total_articles": 50,
  "articles": [
    {
      "title": "AI Technology Trends in 2024",
      "themes": [
        "artificial intelligence",
        "technology trends",
        "machine learning"
      ],
      "word_count": 1200,
      "url": "https://example.com/ai-trends"
    }
  ],
  "theme_analysis": {
    "top_themes": [
      ["artificial intelligence", 15],
      ["technology trends", 12],
      ["machine learning", 10]
    ]
  }
}
```

### Progress Display

```
🚀 STARTING THEME EXTRACTION ANALYSIS
======================================================================
🌐 Target Website: https://www.example.com
📊 Max Articles: 50
🤖 LLM Provider: openai

📋 Analysis will proceed in the following steps:
   1. 🔍 Collect and validate article URLs
   2. 📖 Scrape article content
   3. 🧠 Extract themes using LLM
   4. 📊 Generate analysis reports

🔍 Validating article links (checking 100 potential articles)...
   📊 Validation progress: 50.0% (50/100) - Found 45 valid articles

📖 Scraping Progress: [████████████████████████████████] 100.0% (50/50)
   ✅ Article 50: Technology Innovation in Healthcare
   📄 Title: Breakthrough Medical Devices Transform Patient Care

🧠 Theme Analysis: [████████████████████████████████] 100.0% (50/50)
   📄 Article 50: Technology Innovation in Healthcare
   🏷️  Themes: healthcare technology, medical innovation, patient care
```

## 🗂️ Project Structure

```
AARP/
├── theme_extractor.py          # Core theme extraction system
├── run_theme_analysis.py       # Main command-line interface
├── config.yaml                 # Configuration file
├── requirements.txt            # Python dependencies
├── setup_api_keys.py          # API key setup utility
├── setup_environment.py       # Environment setup
├── advanced_clustering.py     # Clustering analysis
├── advanced_analytics.py      # Analytics and visualizations
└── env_template.txt           # Environment template
```

## 🧪 Testing

Test the system functionality:

```bash
# Test with a small number of articles
python run_theme_analysis.py --url https://www.bbc.com/news --articles 5

# Test different domains
python run_theme_analysis.py --url https://techcrunch.com --articles 10

# Test section restriction
python run_theme_analysis.py --url https://www.aarp.org/health/ --restrict-to-section --articles 10
```

## 📈 Advanced Features

### Hierarchical Clustering

Automatically groups articles by theme similarity:

```bash
python advanced_clustering.py
```

### Advanced Analytics

Generate comprehensive visualizations:

```bash
python advanced_analytics.py
```

### Custom Configuration

Create domain-specific configurations:

```bash
python setup_environment.py
```

## 🔗 Link Scope Control

The system provides control over which links to follow during scraping:

### Section Restriction

When analyzing a specific section like `https://www.aarp.org/health/`, you can choose to:

1. **Stay within section only** (`--restrict-to-section`)

   - Only follows links that start with the same URL path
   - Example: From `https://www.aarp.org/health/`, only follows `https://www.aarp.org/health/...`
   - Prevents exploration of other sections like Money, Travel, etc.

2. **Explore entire website** (default)
   - Follows any links found on the same domain
   - Example: From `https://www.aarp.org/health/`, also follows `https://www.aarp.org/money/`, etc.

### Interactive Selection

When running interactively, the system will ask:

```
🔗 Link Scope Selection
How should the system handle links found on this page?
1. 📍 Stay within this section only
2. 🌐 Explore entire website
Enter your choice (1 or 2):
```

### Command Line Usage

```bash
# Stay within health section only
python run_theme_analysis.py --url https://www.aarp.org/health/ --restrict-to-section

# Explore entire website (default)
python run_theme_analysis.py --url https://www.aarp.org/health/
```

## 🔍 Smart Content Filtering

The system automatically filters out non-article content:

### Excluded Content

- Authentication pages (login, register)
- Legal pages (terms, privacy policy)
- Navigation pages (categories, archives)
- Utility pages (search, contact, help)
- Media galleries and downloads

### Included Content

- News articles and blog posts
- Research papers and studies
- How-to guides and tutorials
- Opinion pieces and analysis

## 🎨 Visualization Outputs

The system generates various visualizations:

- **Word Clouds** - Visual representation of key terms
- **Theme Networks** - Relationship maps between themes
- **Cluster Dendrograms** - Hierarchical article groupings
- **Distribution Charts** - Theme frequency analysis
- **Executive Summaries** - AI-generated insights

## 🛠️ Troubleshooting

### Common Issues

1. **No articles found**

   - Check if the website URL is correct
   - Verify the website structure is supported
   - Adjust filtering settings in config.yaml

2. **Theme extraction fails**

   - Ensure API keys are properly configured
   - Check internet connectivity
   - System will fall back to keyword extraction

3. **Slow performance**
   - Reduce the number of articles
   - Increase request delay
   - Use faster LLM providers

### Debug Mode

```bash
python run_theme_analysis.py --log-level DEBUG
```

## 📄 License

This project is developed for AARP Services Inc. internship assignment.

## 🤝 Contributing

This is an internship project. For questions or issues, please contact the development team.

## 📞 Support

For technical support or questions about the system, please refer to the documentation or contact the development team.
