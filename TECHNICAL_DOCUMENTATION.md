# Technical Documentation

## System Architecture

### Core Components

#### 1. ThemeExtractionSystem (`theme_extractor.py`)

The main orchestrator that coordinates all system components.

**Key Classes:**

- `ThemeExtractionSystem` - Main system controller
- `URLCollector` - Handles web scraping and URL validation
- `ContentExtractor` - Extracts clean content from articles
- `ThemeAnalyzer` - Manages LLM providers and theme extraction
- `AnalysisResult` - Data structure for analysis results
- `Article` - Data structure for individual articles

#### 2. Configuration Management (`ConfigManager`)

Handles YAML configuration loading and validation.

**Features:**

- Dynamic configuration loading
- Environment variable support
- Configuration validation
- Default value handling

#### 3. LLM Provider System

Multi-provider architecture supporting:

- OpenAI GPT models
- Google Gemini
- OpenRouter (LLaMA, Mistral, etc.)
- Universal keyword fallback

### Data Flow

```
User Input → Configuration → URL Collection → Content Extraction → Theme Analysis → Report Generation
```

## Implementation Details

### Web Scraping Architecture

#### URLCollector

```python
class URLCollector:
    def collect_urls(self, max_articles: int) -> List[str]:
        # 1. Fetch main page
        # 2. Extract potential article links
        # 3. Validate article content
        # 4. Return filtered URLs
```

**Smart Filtering:**

- URL pattern matching
- Content validation
- Navigation ratio analysis
- Minimum content length checks

#### ContentExtractor

```python
class ContentExtractor:
    def extract_article(self, url: str) -> Article:
        # 1. Fetch article page
        # 2. Extract title, content, metadata
        # 3. Clean and validate content
        # 4. Return Article object
```

### Theme Analysis System

#### Multi-Provider Architecture

```python
class ThemeAnalyzer:
    def extract_themes(self, content: str, title: str) -> Dict:
        # 1. Try preferred provider
        # 2. Fallback to other providers
        # 3. Universal keyword extraction as last resort
```

#### Provider Implementation

Each provider implements:

- Authentication handling
- Rate limit management
- Error recovery
- Response parsing

### Advanced Analytics

#### Hierarchical Clustering (`advanced_clustering.py`)

- Sentence transformer embeddings
- Agglomerative clustering
- Dendrogram visualization
- Silhouette score optimization

#### Network Analysis (`advanced_analytics.py`)

- Theme co-occurrence networks
- Centrality measures
- Community detection
- Interactive visualizations

## Configuration System

### YAML Structure

```yaml
target_website:
  base_url: ""
  max_articles: 50
  request_delay: 1.0
  timeout: 10

  article_filtering:
    validate_content: true
    min_content_length: 200
    max_navigation_ratio: 0.5

llm:
  preferred_provider: "auto"
  api_keys:
    openai: ""
    gemini: ""
    openrouter: ""

  prompts:
    theme_extraction: |
      Analyze the following article and extract 3-5 key themes:
      Title: {title}
      Content: {content}

output:
  formats: ["json", "csv"]
  json:
    filename: "theme_analysis_report.json"
    pretty_print: true
  csv:
    filename: "theme_analysis_report.csv"
    include_metadata: true
```

## Error Handling

### Graceful Degradation

1. **LLM Failures** → Fallback to next provider
2. **All LLMs Fail** → Universal keyword extraction
3. **Network Issues** → Retry with exponential backoff
4. **Content Extraction Fails** → Skip article, continue processing

### Logging Strategy

- **DEBUG**: Detailed technical information
- **INFO**: Progress updates and successful operations
- **WARNING**: Recoverable issues (suppressed for API failures)
- **ERROR**: Critical failures requiring attention

## Performance Optimization

### Caching Strategy

- URL validation results
- Content extraction results
- LLM responses (optional)

### Parallel Processing

- Concurrent URL validation
- Batch theme extraction
- Parallel visualization generation

### Memory Management

- Streaming content processing
- Garbage collection optimization
- Memory-efficient data structures

## Testing Framework

### Test Categories

1. **Unit Tests** - Individual component testing
2. **Integration Tests** - End-to-end workflow testing
3. **Performance Tests** - Load and stress testing
4. **Cross-Domain Tests** - Multi-website validation

### Testing Approach

The system uses integration testing through the main interface:

- Real-world website testing with `run_theme_analysis.py`
- Cross-domain validation with different website types
- Feature testing with various command-line options
- Output validation through generated reports

## API Integration

### OpenAI Integration

```python
client = OpenAI(api_key=api_key)
response = client.chat.completions.create(
    model="gpt-3.5-turbo",
    messages=[
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ],
    max_tokens=500,
    temperature=0.3
)
```

### Gemini Integration

```python
model = genai.GenerativeModel("gemini-pro")
response = model.generate_content(prompt)
themes = parse_response(response.text)
```

### OpenRouter Integration

```python
client = OpenAI(
    api_key=openrouter_key,
    base_url="https://openrouter.ai/api/v1"
)
# Same interface as OpenAI
```

## Data Structures

### Article

```python
@dataclass
class Article:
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
```

### AnalysisResult

```python
@dataclass
class AnalysisResult:
    analysis_date: str
    total_articles: int
    articles: List[Article]
    summary_stats: Dict[str, Any]
    theme_analysis: Dict[str, Any]
    advanced_analytics: Optional[Dict[str, Any]] = None
```

## Deployment Considerations

### Environment Setup

1. Python 3.8+ required
2. Virtual environment recommended
3. API keys configuration
4. SSL certificate handling

### Scalability

- Horizontal scaling through process parallelization
- Database integration for large-scale deployments
- Caching layer for improved performance
- Load balancing for high-traffic scenarios

### Security

- API key encryption
- Input validation
- Rate limiting
- SSL/TLS enforcement

## Monitoring and Maintenance

### Logging

- Structured logging with JSON format
- Log rotation and archival
- Performance metrics tracking
- Error alerting

### Health Checks

- API endpoint availability
- System resource monitoring
- Performance benchmarking
- Automated testing

## Extension Points

### Custom LLM Providers

```python
class CustomLLMProvider:
    def extract_themes(self, content: str, title: str) -> Dict:
        # Custom implementation
        pass
```

### Custom Analytics

```python
class CustomAnalytics:
    def analyze(self, articles: List[Article]) -> Dict:
        # Custom analysis implementation
        pass
```

### Custom Output Formats

```python
class CustomExporter:
    def export(self, result: AnalysisResult) -> str:
        # Custom export implementation
        pass
```

## Development Guidelines

### Code Style

- PEP 8 compliance
- Type hints for all functions
- Comprehensive docstrings
- Modular design principles

### Testing Requirements

- 80%+ code coverage
- All public methods tested
- Integration tests for workflows
- Performance benchmarks

### Documentation Standards

- README for user documentation
- Technical docs for developers
- API documentation
- Configuration examples
