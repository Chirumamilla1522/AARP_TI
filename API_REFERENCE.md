# API Reference

This document describes the public APIs exposed by the repository, including core classes, functions, command-line interface, and the Streamlit web application. It also provides practical examples to get started quickly.

### Modules Covered
- `theme_extractor.py` — Core pipeline for theme extraction
- `advanced_analytics.py` — Optional analytics, clustering, visualizations, summaries
- `advanced_clustering.py` — Optional advanced clustering and knowledge-graph utilities
- `run_theme_analysis.py` — Command-line interface (CLI)
- `streamlit_app.py` — Streamlit web application
- `launch_web_app.py` — Helper to start the web UI
- `setup_environment.py`, `setup_api_keys.py` — Setup helpers

## Installation

- Python 3.9+
- Install dependencies:

```bash
pip install -r requirements.txt
```

- Optional providers (only if you plan to use LLM-based extraction):
  - OpenAI: set `OPENAI_API_KEY`
  - Google Gemini: set `GEMINI_API_KEY`
  - OpenRouter: set `OPENROUTER_API_KEY`

## Quick Start

### Programmatic usage

```python
from theme_extractor import ThemeExtractionSystem

system = ThemeExtractionSystem("config.yaml")
result = system.analyze_website(max_articles=25)

if result:
    system.print_summary(result)
    system.print_detailed_themes(result)
```

### Command line

```bash
python run_theme_analysis.py --url https://www.example.com --articles 25 --output-formats json csv
```

### Streamlit web app

```bash
python launch_web_app.py
# or
streamlit run streamlit_app.py
```

---

## Data Models (theme_extractor)

### `Article`
- Fields: `title: str`, `url: str`, `content: str`, `publish_date: Optional[str]`, `author: Optional[str]`, `category: Optional[str]`, `themes: Optional[List[str]]`, `summary: Optional[str]`, `word_count: Optional[int]`, `extraction_timestamp: Optional[str]`.

### `AnalysisResult`
- Fields: `analysis_date: str`, `total_articles: int`, `articles: List[Article]`, `summary_stats: Dict[str, Any]`, `theme_analysis: Dict[str, Any]`, `advanced_analytics: Optional[Dict[str, Any]]`.

---

## Core Pipeline (theme_extractor)

### `ConfigManager(config_path: str = "config.yaml")`
- Purpose: Load and validate YAML config, provide `get()` with dot-notation access.
- Methods:
  - `get(key: str, default: Any = None) -> Any`

Example:
```python
from theme_extractor import ConfigManager
cfg = ConfigManager("config.yaml")
base_url = cfg.get("target_website.base_url", "https://example.com")
```

### `URLCollector(config: ConfigManager)`
- Purpose: Discover and validate article URLs for the target website.
- Key method:
  - `collect_urls(max_articles: int | None = None) -> List[str]`

Notes: Honors configuration such as `target_website.base_url`, request delay, timeouts, include/exclude URL patterns, and optional content validation.

Example:
```python
from theme_extractor import ConfigManager, URLCollector
collector = URLCollector(ConfigManager("config.yaml"))
urls = collector.collect_urls(max_articles=20)
```

### `ContentExtractor(config: ConfigManager)`
- Purpose: Scrape and clean article pages.
- Key methods:
  - `extract_article(url: str) -> Article | None`

Notes: Uses CSS selectors from config to extract `title`, `content`, `author`, `publish_date`, `category`; validates content length; strips ads and boilerplate.

Example:
```python
from theme_extractor import ConfigManager, ContentExtractor
extractor = ContentExtractor(ConfigManager("config.yaml"))
article = extractor.extract_article("https://example.com/article")
```

### `ThemeAnalyzer(config: ConfigManager)`
- Purpose: Extract high-level themes using LLMs (OpenAI, Gemini, OpenRouter) with a universal fallback.
- Key methods:
  - `extract_themes(content: str, title: str = "") -> Dict[str, Any]`

Returns: A dict with at least `{"themes": List[str]}` on success. Provider selection is controlled via `llm.preferred_provider` and available API keys.

Example:
```python
from theme_extractor import ConfigManager, ThemeAnalyzer
analyzer = ThemeAnalyzer(ConfigManager("config.yaml"))
res = analyzer.extract_themes(article.content, article.title)
themes = res.get("themes", [])
```

### `ResultExporter(config: ConfigManager)`
- Purpose: Persist `AnalysisResult` to JSON, CSV, and optionally PowerPoint.
- Key method:
  - `export_results(analysis_result: AnalysisResult) -> None`

Formats controlled by `output.formats` (e.g., `json`, `csv`, `pptx`).

### `ThemeExtractionSystem(config_path: str = "config.yaml")`
- Purpose: End-to-end orchestration of the full pipeline.
- Key methods:
  - `analyze_website(max_articles: int | None = None) -> AnalysisResult`
  - `print_summary(analysis_result: AnalysisResult) -> None`
  - `print_detailed_themes(analysis_result: AnalysisResult) -> None`

Example (complete flow):
```python
from theme_extractor import ThemeExtractionSystem
system = ThemeExtractionSystem("config.yaml")
result = system.analyze_website(max_articles=25)
if result:
    system.print_summary(result)
    system.print_detailed_themes(result)
```

---

## Advanced Analytics (optional) — `advanced_analytics`

These utilities operate on lists of themes or `AnalysisResult`-derived structures and are used automatically when available by `ThemeExtractionSystem`.

### `ThemeClusterer()`
- `cluster_themes_kmeans(themes: List[str], n_clusters: int = 5) -> Dict[str, Any]`
- `cluster_themes_lda(themes: List[str], n_topics: int = 5) -> Dict[str, Any]`

Returns: clustering dicts with fields like `clusters`, `cluster_labels`, metrics.

### `ThemeVisualizer()`
- `create_wordcloud(themes: List[str], title: str = "Theme Word Cloud") -> str` (path to PNG)
- `create_theme_network(themes: List[str], title: str = "Theme Network") -> str` (path to PNG)
- `create_theme_distribution(theme_counts: List[Tuple[str, int]], title: str = "Theme Distribution") -> str`
- `create_cluster_visualization(clusters: Dict[str, List[str]], title: str = "Theme Clusters") -> str`

### `ExecutiveSummaryGenerator(config)`
- `generate_summary(analysis_result: Dict[str, Any]) -> str` — Markdown executive summary.

### `AdvancedAnalytics(config)`
- `analyze_themes_advanced(articles: List[Dict[str, Any]]) -> Dict[str, Any]`

Returns: Dict with `theme_counts`, `clustering`, `visualizations` (file paths), and `executive_summary` + filename.

Example:
```python
from advanced_analytics import AdvancedAnalytics
advanced = AdvancedAnalytics(config={})
articles = [{"title": a.title, "themes": a.themes or [], "word_count": a.word_count or 0} for a in result.articles]
outputs = advanced.analyze_themes_advanced(articles)
```

---

## Advanced Clustering (optional) — `advanced_clustering`

### `AdvancedContentClustering(config: Dict | None = None)`
- Text embeddings are TF‑IDF-based by default.

Key methods:
- `prepare_data(articles: List[Dict]) -> pd.DataFrame`
- `generate_embeddings(texts: List[str]) -> np.ndarray`
- `hierarchical_clustering(embeddings: np.ndarray, n_clusters: int = 5) -> Dict`
- `dbscan_clustering(embeddings: np.ndarray, eps: float = 0.5, min_samples: int = 5) -> Dict`
- `spectral_clustering(embeddings: np.ndarray, n_clusters: int = 5) -> Dict`
- `dynamic_topic_modeling(articles: List[Dict], time_windows: int = 4) -> Dict`
- `build_knowledge_graph(articles: List[Dict]) -> networkx.Graph`
- `community_detection(G: nx.Graph) -> Dict`
- `influence_analysis(G: nx.Graph) -> Dict`
- `graph_neural_network_analysis(G: nx.Graph) -> Dict` (if PyG available)
- `run_comprehensive_analysis(articles: List[Dict]) -> Dict`
- `create_visualizations(results: Dict, output_dir: str = "advanced_analytics") -> Dict`
- `generate_executive_summary(results: Dict) -> str`
- `save_results(results: Dict, output_dir: str = "advanced_analytics") -> Dict`

Example:
```python
from advanced_clustering import AdvancedContentClustering

acc = AdvancedContentClustering({})
df = acc.prepare_data([{"title": a.title, "themes": a.themes or [], "content": a.title, "url": a.url} for a in result.articles])
emb = acc.generate_embeddings(df["content"].tolist())
clusters = acc.hierarchical_clustering(emb, n_clusters=6)
results = {"clustering": {"hierarchical": clusters}, "metadata": {"n_articles": len(df)}}
files = acc.save_results(results, ".")
```

---

## Command-Line Interface — `run_theme_analysis.py`

Run `python run_theme_analysis.py --help` to see all options.

Key arguments:
- `--config, -c` path to config file (default: `config.yaml`)
- `--url, -u` target base URL
- `--articles, -a` max articles to analyze
- `--restrict-to-section` restrict to the same URL path/section
- `--delay` request delay (seconds)
- `--timeout` request timeout (seconds)
- `--include-patterns` CSV of URL regex/glob patterns to include
- `--exclude-patterns` CSV of URL regex/glob patterns to exclude
- `--title-selectors` CSV of CSS selectors for titles
- `--content-selectors` CSV of CSS selectors for content
- `--author-selectors` CSV of CSS selectors for author
- `--date-selectors` CSV of CSS selectors for date
- `--category-selectors` CSV of CSS selectors for category
- `--min-length` minimum content length for article validation
- `--max-length` maximum content length
- `--llm-provider` one of `auto|openai|gemini|openrouter`
- `--output-formats` CSV list: `json,csv,pptx`
- `--verbose, -v` enable verbose logging
- `--dry-run` config-only validation without execution

Example:
```bash
python run_theme_analysis.py \
  --url https://www.aarp.org/health/ \
  --articles 25 \
  --restrict-to-section \
  --output-formats json,csv
```

---

## Streamlit Web App — `streamlit_app.py`

Start:
```bash
python launch_web_app.py
# or
streamlit run streamlit_app.py
```

Features:
- Sidebar: API key inputs (OpenAI, Gemini, OpenRouter)
- Quick Start: URL, article count, provider selection, advanced request settings
- Visualizations: Top themes chart, word cloud, clustering overview, theme network
- Downloads: JSON and CSV results

Programmatic functions you may reuse:
- `initialize_session_state()`
- `create_api_key_sidebar() -> Dict[str, str]`
- `create_simple_sidebar() -> Dict[str, Any]`
- `setup_theme_extraction_system(api_keys: Dict[str, str], config: Dict) -> ThemeExtractionSystem`
- Visualization helpers: `create_theme_analysis_charts`, `create_word_cloud`, `create_theme_clustering_analysis`, `create_theme_network_visualization`
- `display_analysis_results(results)`
- `main()` — app entry point

Minimal programmatic run (headless usage of Streamlit helpers):
```python
import os
from streamlit_app import setup_theme_extraction_system

api_keys = {
  "openai": os.getenv("OPENAI_API_KEY", ""),
  "gemini": os.getenv("GEMINI_API_KEY", ""),
  "openrouter": os.getenv("OPENROUTER_API_KEY", ""),
}
config = {"url": "https://example.com", "max_articles": 25, "request_delay": 1.0, "timeout": 10, "restrict_to_section": False, "min_content_length": 200}
system = setup_theme_extraction_system(api_keys, config)
result = system.analyze_website()
```

---

## Setup Helpers

### `setup_environment.py`
- `create_env_file()` — writes `.env.template`
- `check_dependencies() -> bool` — checks and prints required/optional packages
- `create_directories()` — make common output directories
- `main()`

### `setup_api_keys.py`
- `load_config() -> Dict | None` — load `config.yaml`
- `save_config(config: Dict) -> bool` — save to `config.yaml`
- `setup_api_keys() -> bool` — interactive key setup for OpenAI, Gemini, OpenRouter
- `main()`

### `launch_web_app.py`
- `check_requirements() -> bool`
- `launch_streamlit() -> bool`
- `main()`

---

## Configuration Overview (selected keys)

- `target_website.base_url: str`
- `target_website.max_articles: int`
- `target_website.request_delay: float`
- `target_website.timeout: int`
- `target_website.restrict_to_section: bool`
- `target_website.url_patterns.include: List[str]`
- `target_website.url_patterns.exclude: List[str]`
- `content_extraction.selectors.title|content|author|publish_date|category: List[str]`
- `content_extraction.cleaning.min_content_length: int`
- `content_extraction.cleaning.max_content_length: int`
- `llm.preferred_provider: auto|openai|gemini|openrouter`
- `llm.api_keys.openai|gemini|openrouter: str`
- `output.formats: List[str]` (e.g., `json`, `csv`, `pptx`)

---

## Error Handling & Logging

- Logging is configured within modules. For verbose output, run the CLI with `--verbose` or adjust logging levels in code.
- Network operations use timeouts and best-effort fallbacks (e.g., universal keyword extraction if LLM provider not available).

---

## End-to-End Example

```python
from theme_extractor import ThemeExtractionSystem

system = ThemeExtractionSystem("config.yaml")
result = system.analyze_website(max_articles=50)
if result:
    print("Top themes:")
    for theme, count in result.theme_analysis.get("top_themes", [])[:10]:
        print(f"- {theme}: {count}")
```