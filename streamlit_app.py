import streamlit as st
import pandas as pd
import json
import os
import tempfile
import time
import logging
from datetime import datetime
import plotly.express as px
import plotly.graph_objects as go
from wordcloud import WordCloud
import matplotlib.pyplot as plt
import io
import base64
from typing import Dict, List, Optional

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Import your existing system
from theme_extractor import ThemeExtractionSystem

# Try to import advanced analytics (optional)
try:
    from advanced_analytics import AdvancedAnalytics
    ADVANCED_ANALYTICS_AVAILABLE = True
except ImportError:
    ADVANCED_ANALYTICS_AVAILABLE = False
    logger.debug("Advanced analytics not available - running in streamlined mode")

try:
    from advanced_clustering import AdvancedContentClustering
    ADVANCED_CLUSTERING_AVAILABLE = True
except ImportError:
    ADVANCED_CLUSTERING_AVAILABLE = False
    logger.debug("Advanced clustering not available - running in streamlined mode")

# Page configuration
st.set_page_config(
    page_title="Theme Extraction System",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Enhanced Custom CSS for better styling
st.markdown("""
<style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    /* Global Styles */
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1200px;
    }
    
    /* Headers */
    .main-header {
        font-family: 'Inter', sans-serif;
        font-size: 3.5rem;
        font-weight: 700;
        color: #1e3a8a;
        text-align: center;
        margin-bottom: 1rem;
        background: linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    
    .sub-header {
        font-family: 'Inter', sans-serif;
        font-size: 1.8rem;
        font-weight: 600;
        color: #374151;
        margin-bottom: 1.5rem;
        text-align: center;
    }
    
    .section-header {
        font-family: 'Inter', sans-serif;
        font-size: 1.4rem;
        font-weight: 600;
        color: #1f2937;
        margin-top: 2rem;
        margin-bottom: 1rem;
        padding-bottom: 0.5rem;
        border-bottom: 2px solid #e5e7eb;
    }
    
    /* Cards and Boxes */
    .info-card {
        background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%);
        padding: 1.5rem;
        border-radius: 12px;
        border: 1px solid #e2e8f0;
        margin: 1rem 0;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    }
    
    .success-card {
        background: linear-gradient(135deg, #ecfdf5 0%, #d1fae5 100%);
        color: #065f46;
        padding: 1.5rem;
        border-radius: 12px;
        border: 1px solid #a7f3d0;
        margin: 1rem 0;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    }
    
    .warning-card {
        background: linear-gradient(135deg, #fffbeb 0%, #fef3c7 100%);
        color: #92400e;
        padding: 1.5rem;
        border-radius: 12px;
        border: 1px solid #fde68a;
        margin: 1rem 0;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    }
    
    .error-card {
        background: linear-gradient(135deg, #fef2f2 0%, #fecaca 100%);
        color: #991b1b;
        padding: 1.5rem;
        border-radius: 12px;
        border: 1px solid #fca5a5;
        margin: 1rem 0;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    }
    
    /* Links and Buttons */
    .api-link {
        display: inline-block;
        background: linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%);
        color: white !important;
        padding: 0.75rem 1.5rem;
        border-radius: 8px;
        text-decoration: none;
        font-weight: 600;
        margin: 0.5rem;
        transition: all 0.3s ease;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    }
    
    .api-link:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 15px -3px rgba(0, 0, 0, 0.1);
        text-decoration: none;
        color: white !important;
    }
    
    .article-link {
        display: inline-block;
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
        color: white !important;
        padding: 0.5rem 1rem;
        border-radius: 6px;
        text-decoration: none;
        font-weight: 500;
        margin: 0.25rem;
        transition: all 0.3s ease;
        font-size: 0.9rem;
    }
    
    .article-link:hover {
        transform: translateY(-1px);
        box-shadow: 0 4px 8px -2px rgba(0, 0, 0, 0.1);
        text-decoration: none;
        color: white !important;
    }
    
    /* Metrics */
    .metric-card {
        background: white;
        padding: 1.5rem;
        border-radius: 12px;
        border: 1px solid #e5e7eb;
        text-align: center;
        box-shadow: 0 2px 4px -1px rgba(0, 0, 0, 0.06);
        margin: 0.5rem;
    }
    
    .metric-value {
        font-size: 2.5rem;
        font-weight: 700;
        color: #1e3a8a;
        margin-bottom: 0.5rem;
    }
    
    .metric-label {
        font-size: 0.9rem;
        color: #6b7280;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    
    /* Progress bars */
    .stProgress > div > div > div > div {
        background: linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%);
        border-radius: 4px;
    }
    
    /* Sidebar improvements */
    .css-1d391kg {
        background-color: #f8fafc;
    }
    
    /* Tables */
    .dataframe {
        border-radius: 8px;
        overflow: hidden;
        box-shadow: 0 2px 4px -1px rgba(0, 0, 0, 0.06);
    }
    
    /* Feature highlight box */
    .feature-box {
        background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%);
        border: 2px solid #0ea5e9;
        border-radius: 12px;
        padding: 1.5rem;
        margin: 1rem 0;
        text-align: center;
    }
    
    .feature-title {
        font-size: 1.2rem;
        font-weight: 600;
        color: #0c4a6e;
        margin-bottom: 0.5rem;
    }
    
    .feature-description {
        color: #0369a1;
        font-size: 0.95rem;
        line-height: 1.5;
    }
    
    /* URL Input Styling */
    .stTextInput > div > div > input {
        font-size: 1.2rem !important;
        padding: 1rem !important;
        border-radius: 12px !important;
        border: 2px solid #e5e7eb !important;
        text-align: center !important;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #3b82f6 !important;
        box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1) !important;
    }
</style>
""", unsafe_allow_html=True)

def initialize_session_state():
    """Initialize session state variables"""
    if 'analysis_complete' not in st.session_state:
        st.session_state.analysis_complete = False
    if 'analysis_results' not in st.session_state:
        st.session_state.analysis_results = None
    if 'progress_placeholder' not in st.session_state:
        st.session_state.progress_placeholder = None

def create_api_key_sidebar():
    """Create sidebar for API key configuration"""
    st.sidebar.markdown("## 🔑 API Key Configuration")
    
    # API Key input section
    st.sidebar.markdown("### Enter Your API Keys")
    st.sidebar.markdown("*You only need ONE API key to get started!*")
    
    # OpenAI API Key
    openai_key = st.sidebar.text_input(
        "OpenAI API Key",
        type="password",
        placeholder="sk-...",
        help="Get your key at: https://platform.openai.com/api-keys"
    )
    
    # Gemini API Key
    gemini_key = st.sidebar.text_input(
        "Google Gemini API Key",
        type="password",
        placeholder="AI...",
        help="Get your key at: https://aistudio.google.com/app/apikey"
    )
    
    # OpenRouter API Key
    openrouter_key = st.sidebar.text_input(
        "OpenRouter API Key",
        type="password",
        placeholder="sk-...",
        help="Get your key at: https://openrouter.ai/keys"
    )
    
    # API Key Status
    api_keys = {
        'openai': openai_key,
        'gemini': gemini_key,
        'openrouter': openrouter_key
    }
    
    configured_keys = [provider for provider, key in api_keys.items() if key]
    
    if configured_keys:
        st.sidebar.success(f"✅ Configured: {', '.join(configured_keys).upper()}")
    else:
        st.sidebar.warning("⚠️ No API keys configured. Will use keyword extraction.")
    
    # API Key Information
    with st.sidebar.expander("📋 How to Get API Keys", expanded=False):
        st.markdown("""
        <div style="text-align: center; margin-bottom: 1rem;">
            <h4 style="color: #1f2937; margin-bottom: 1rem;">🚀 Get Your API Keys</h4>
        </div>
        """, unsafe_allow_html=True)
        
        # OpenAI
        st.markdown("""
        <div style="background: linear-gradient(135deg, #dbeafe 0%, #bfdbfe 100%); padding: 1rem; border-radius: 8px; margin-bottom: 1rem;">
            <h5 style="color: #1e40af; margin-bottom: 0.5rem;">🔵 OpenAI (Best Quality)</h5>
            <p style="color: #374151; font-size: 0.9rem; margin-bottom: 0.5rem;">Premium AI models with excellent results</p>
            <a href="https://platform.openai.com/api-keys" target="_blank" class="api-link">Get OpenAI API Key</a>
            <p style="color: #dc2626; font-size: 0.8rem; margin-top: 0.5rem;">⚠️ Requires payment method</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Gemini
        st.markdown("""
        <div style="background: linear-gradient(135deg, #dcfce7 0%, #bbf7d0 100%); padding: 1rem; border-radius: 8px; margin-bottom: 1rem;">
            <h5 style="color: #166534; margin-bottom: 0.5rem;">🟢 Google Gemini (Free Tier)</h5>
            <p style="color: #374151; font-size: 0.9rem; margin-bottom: 0.5rem;">Fast and accurate with generous free limits</p>
            <a href="https://aistudio.google.com/app/apikey" target="_blank" class="api-link" style="background: linear-gradient(135deg, #10b981 0%, #059669 100%);">Get Gemini API Key</a>
            <p style="color: #16a34a; font-size: 0.8rem; margin-top: 0.5rem;">✅ Generous free tier available</p>
        </div>
        """, unsafe_allow_html=True)
        
        # OpenRouter
        st.markdown("""
        <div style="background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%); padding: 1rem; border-radius: 8px; margin-bottom: 1rem;">
            <h5 style="color: #92400e; margin-bottom: 0.5rem;">🟡 OpenRouter (Open Source)</h5>
            <p style="color: #374151; font-size: 0.9rem; margin-bottom: 0.5rem;">Access to various open-source models</p>
            <a href="https://openrouter.ai/keys" target="_blank" class="api-link" style="background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);">Get OpenRouter API Key</a>
            <p style="color: #d97706; font-size: 0.8rem; margin-top: 0.5rem;">💰 Pay-per-use pricing</p>
        </div>
        """, unsafe_allow_html=True)
    
    return api_keys

def create_simple_sidebar():
    """Create simplified sidebar with just advanced options"""
    
    # Advanced options (collapsed by default)
    with st.sidebar.expander("🔧 Advanced Options", expanded=False):
        request_delay = st.slider(
            "Request Delay (seconds)",
            min_value=0.5,
            max_value=5.0,
            value=1.0,
            step=0.5,
            help="Delay between requests to avoid rate limiting"
        )
        
        timeout = st.slider(
            "Request Timeout (seconds)",
            min_value=5,
            max_value=30,
            value=10,
            step=5,
            help="Timeout for each request"
        )
        
        min_content_length = st.slider(
            "Minimum Content Length",
            min_value=100,
            max_value=1000,
            value=200,
            step=50,
            help="Minimum article length in characters"
        )
    
    return {
        'request_delay': request_delay,
        'timeout': timeout,
        'min_content_length': min_content_length
    }

def setup_theme_extraction_system(api_keys: Dict[str, str], config: Dict):
    """Setup the theme extraction system with provided configuration"""
    # Set environment variables for API keys
    for provider, key in api_keys.items():
        if key:
            os.environ[f"{provider.upper()}_API_KEY"] = key
    
    # Create system instance
    system = ThemeExtractionSystem()
    
    # Update configuration using the underlying config dictionary
    # The ConfigManager.config is the actual dictionary we need to modify
    try:
        # Ensure required sections exist
        if 'target_website' not in system.config.config:
            system.config.config['target_website'] = {}
        if 'llm' not in system.config.config:
            system.config.config['llm'] = {}
            
        # Update target website configuration
        system.config.config['target_website']['base_url'] = config['url']
        system.config.config['target_website']['max_articles'] = config['max_articles']
        system.config.config['target_website']['request_delay'] = config['request_delay']
        system.config.config['target_website']['timeout'] = config['timeout']
        system.config.config['target_website']['restrict_to_section'] = config['restrict_to_section']
        
        # Make sure the article_filtering section exists
        if 'article_filtering' not in system.config.config['target_website']:
            system.config.config['target_website']['article_filtering'] = {}
        
        system.config.config['target_website']['article_filtering']['min_content_length'] = config['min_content_length']
        
        # Set preferred provider if specified
        if config.get('preferred_provider') and config['preferred_provider'] != 'auto':
            system.config.config['llm']['preferred_provider'] = config['preferred_provider']
            
    except Exception as e:
        logger.error(f"Configuration setup error: {e}")
        # Fallback to basic configuration
        system.config.config.update({
            'target_website': {
                'base_url': config['url'],
                'max_articles': config['max_articles'],
                'request_delay': config['request_delay'],
                'timeout': config['timeout'],
                'restrict_to_section': config['restrict_to_section'],
                'article_filtering': {
                    'min_content_length': config['min_content_length']
                }
            },
            'llm': {
                'preferred_provider': config.get('preferred_provider', 'auto')
            }
        })
    
    return system

def display_progress_updates(system, progress_bar, status_text):
    """Display real-time progress updates"""
    class StreamlitProgressCallback:
        def __init__(self, progress_bar, status_text):
            self.progress_bar = progress_bar
            self.status_text = status_text
            self.current_step = 0
            self.total_steps = 4
        
        def update_step(self, step_name, progress=None):
            self.current_step += 1
            step_progress = self.current_step / self.total_steps
            self.progress_bar.progress(step_progress)
            self.status_text.text(f"Step {self.current_step}/{self.total_steps}: {step_name}")
        
        def update_progress(self, message, progress=None):
            if progress is not None:
                self.progress_bar.progress(progress)
            self.status_text.text(message)
    
    return StreamlitProgressCallback(progress_bar, status_text)

def create_theme_analysis_charts(results):
    """Create interactive charts for theme analysis"""
    if not results or not results.theme_analysis:
        return None
    
    theme_data = results.theme_analysis
    
    # Top themes chart
    if 'top_themes' in theme_data:
        themes, counts = zip(*theme_data['top_themes'][:10])
        
        fig_bar = px.bar(
            x=list(counts),
            y=list(themes),
            orientation='h',
            title="Top 10 Themes by Frequency",
            labels={'x': 'Frequency', 'y': 'Themes'},
            color=list(counts),
            color_continuous_scale='viridis'
        )
        fig_bar.update_layout(height=500, showlegend=False)
        
        return fig_bar
    
    return None

def create_word_cloud(results):
    """Create word cloud from themes"""
    if not results or not results.articles:
        return None
    
    # Collect all themes
    all_themes = []
    for article in results.articles:
        if article.themes:
            all_themes.extend(article.themes)
    
    if not all_themes:
        return None
    
    try:
        # Create word cloud
        text = ' '.join(all_themes)
        wordcloud = WordCloud(
            width=800,
            height=400,
            background_color='white',
            colormap='viridis',
            max_words=50
        ).generate(text)
        
        # Convert to image
        fig, ax = plt.subplots(figsize=(10, 5))
        ax.imshow(wordcloud, interpolation='bilinear')
        ax.axis('off')
        
        # Save to bytes
        img_buffer = io.BytesIO()
        plt.savefig(img_buffer, format='png', bbox_inches='tight', dpi=300)
        img_buffer.seek(0)
        plt.close()
        
        return img_buffer
    except Exception as e:
        st.warning(f"Could not generate word cloud: {e}")
        return None

def display_analysis_results(results):
    """Display comprehensive analysis results"""
    if not results:
        st.error("No results to display")
        return
    
    # Summary statistics
    st.markdown("## 📊 Analysis Summary")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Articles", results.total_articles)
    
    with col2:
        successful_articles = len([a for a in results.articles if a.themes])
        st.metric("Successful Extractions", successful_articles)
    
    with col3:
        if results.theme_analysis and results.theme_analysis.get('top_themes'):
            unique_themes = len(results.theme_analysis['top_themes'])
            st.metric("Unique Themes", unique_themes)
    
    with col4:
        if results.articles:
            avg_word_count = sum(a.word_count or 0 for a in results.articles) / len(results.articles)
            st.metric("Avg Word Count", f"{avg_word_count:.0f}")
    
    # Theme analysis chart
    st.markdown("## 📈 Theme Analysis")
    
    chart = create_theme_analysis_charts(results)
    if chart:
        st.plotly_chart(chart, use_container_width=True)
    else:
        st.info("No theme data available for visualization")
    
    # Word cloud
    st.markdown("## ☁️ Theme Word Cloud")
    
    word_cloud_img = create_word_cloud(results)
    if word_cloud_img:
        st.image(word_cloud_img, use_column_width=True)
    else:
        st.info("No themes available for word cloud generation")
    
    # Detailed results
    st.markdown("## 📋 Detailed Results")
    
    # Articles with themes
    articles_with_themes = [a for a in results.articles if a.themes]
    
    if articles_with_themes:
        st.markdown('<h3 class="section-header">📄 Analyzed Articles</h3>', unsafe_allow_html=True)
        
        # Display articles in a more visually appealing way
        for i, article in enumerate(articles_with_themes, 1):
            title = article.title or 'N/A'
            themes = article.themes or []
            word_count = article.word_count or 0
            url = article.url or 'N/A'
            
            # Create article card
            st.markdown(f"""
            <div class="info-card" style="margin-bottom: 1rem;">
                <h4 style="color: #1f2937; margin-bottom: 0.5rem;">📖 {i}. {title}</h4>
                <p style="color: #4b5563; margin-bottom: 0.5rem;"><strong>Themes:</strong> {', '.join(themes) if themes else 'No themes extracted'}</p>
                <p style="color: #6b7280; margin-bottom: 0.5rem;"><strong>Word Count:</strong> {word_count:,}</p>
                <a href="{url}" target="_blank" class="article-link">🔗 View Original Article</a>
            </div>
            """, unsafe_allow_html=True)
        
        # Also show as table for those who prefer it
        with st.expander("📊 View as Table", expanded=False):
            df_data = []
            for article in articles_with_themes:
                title = article.title or 'N/A'
                title_display = title[:80] + '...' if len(title) > 80 else title
                df_data.append({
                    'Title': title_display,
                    'Themes': ', '.join(article.themes or []),
                    'Word Count': article.word_count or 0,
                    'URL': article.url or 'N/A'
                })
            
            df = pd.DataFrame(df_data)
            st.dataframe(df, use_container_width=True)
        
        # Download options
        st.markdown('<h3 class="section-header">💾 Download Results</h3>', unsafe_allow_html=True)
        
        st.markdown("""
        <div class="info-card">
            <p style="color: #4b5563; margin-bottom: 1rem;">Save your analysis results in your preferred format:</p>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # JSON download
            # Convert dataclass to dictionary with proper serialization
            def make_serializable(obj):
                """Convert objects to JSON serializable format"""
                if hasattr(obj, '__dict__'):
                    return obj.__dict__
                elif isinstance(obj, (list, tuple)):
                    return [make_serializable(item) for item in obj]
                elif isinstance(obj, dict):
                    return {key: make_serializable(value) for key, value in obj.items()}
                elif hasattr(obj, 'isoformat'):  # datetime objects
                    return obj.isoformat()
                else:
                    return obj
            
            try:
                # Create a simplified version for JSON export
                results_dict = {
                    'analysis_date': results.analysis_date,
                    'total_articles': results.total_articles,
                    'articles': [
                        {
                            'title': article.title,
                            'url': article.url,
                            'themes': article.themes,
                            'word_count': article.word_count,
                            'author': article.author,
                            'category': article.category,
                            'publish_date': article.publish_date
                        }
                        for article in results.articles
                    ],
                    'theme_analysis': results.theme_analysis,
                    'summary_stats': results.summary_stats
                }
                json_data = json.dumps(results_dict, indent=2, ensure_ascii=False)
            except Exception as e:
                # Fallback to a basic structure if there are still serialization issues
                results_dict = {
                    'analysis_date': str(results.analysis_date),
                    'total_articles': results.total_articles,
                    'articles': len(results.articles),
                    'themes_extracted': len([a for a in results.articles if a.themes]),
                    'error': f"Full export failed: {str(e)}"
                }
                json_data = json.dumps(results_dict, indent=2, ensure_ascii=False)
            st.download_button(
                label="📄 Download JSON",
                data=json_data,
                file_name=f"theme_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json",
                use_container_width=True
            )
        
        with col2:
            # CSV download
            csv_data = df.to_csv(index=False)
            st.download_button(
                label="📊 Download CSV",
                data=csv_data,
                file_name=f"theme_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv",
                use_container_width=True
            )
    else:
        st.warning("No articles with extracted themes found")

def main():
    """Main Streamlit application"""
    initialize_session_state()
    
    # Compact Header
    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown('<h1 class="main-header" style="margin-bottom: 0.5rem;">🧠 Theme Extraction System</h1>', unsafe_allow_html=True)
        st.markdown('<p class="sub-header" style="margin-bottom: 1rem;">AI-powered theme extraction from any website</p>', unsafe_allow_html=True)
    
    with col2:
        if not ADVANCED_ANALYTICS_AVAILABLE or not ADVANCED_CLUSTERING_AVAILABLE:
            st.info("ℹ️ Streamlined Mode")
    
    # Sidebar configuration
    api_keys = create_api_key_sidebar()
    advanced_config = create_simple_sidebar()
    
    # Initialize main config
    config = {
        'url': '',
        'max_articles': 25,
        'restrict_to_section': False,
        'preferred_provider': 'auto',
        'available_providers': ['openai', 'gemini', 'openrouter'],
        **advanced_config
    }
    
    # Compact Analysis Configuration Section
    st.markdown('<h3 class="section-header">🚀 Quick Start Analysis</h3>', unsafe_allow_html=True)
    
    # Create a compact configuration section
    config_container = st.container()
    with config_container:
        # URL Input Row
        st.markdown("**🌐 Website URL:**")
        url_input = st.text_input(
            label="Website URL",
            value=config.get('url', ''),
            placeholder="https://www.example.com",
            help="Enter the full URL including https://",
            key="main_url_input",
            label_visibility="collapsed"
        )
        
        # Update config with the new URL
        if url_input:
            config['url'] = url_input
        
        # Configuration Options in 3 columns
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("**📊 Articles:**")
            config['max_articles'] = st.selectbox(
                "Number of articles",
                options=[10, 25, 50, 100],
                index=1,
                label_visibility="collapsed"
            )
        
        with col2:
            st.markdown("**⚙️ Scope:**")
            config['restrict_to_section'] = st.checkbox(
                "Section only",
                value=config.get('restrict_to_section', False),
                help="Only analyze articles from the same URL path/section"
            )
        
        with col3:
            st.markdown("**🤖 Provider:**")
            provider_options = ["Auto"] + [p.upper() for p in config.get('available_providers', ['openai', 'gemini', 'openrouter'])]
            config['preferred_provider'] = st.selectbox(
                "LLM Provider",
                options=provider_options,
                index=0,
                label_visibility="collapsed"
            ).lower()
        
        # Analysis button
        if url_input:
            st.markdown("---")
            start_analysis = st.button(
                "🚀 Start Theme Analysis",
                use_container_width=True,
                type="primary"
            )
            
            if start_analysis:
                # Store that analysis was started from main button
                st.session_state.start_analysis_main = True
                st.rerun()
        else:
            st.markdown("---")
            st.info("👆 Enter a website URL above to start analysis")
    
    # Main content area
    if not config['url']:
        st.markdown("""
        <div class="info-card">
            <h3 style="color: #1f2937; margin-bottom: 0.5rem;">🚀 Getting Started</h3>
            <p style="color: #4b5563; font-size: 1rem; margin-bottom: 0.5rem;">Analyze articles from any website and extract key themes using AI.</p>
            <p style="color: #1f2937; font-weight: 600; margin-bottom: 0.5rem;">Quick steps: Add API key → Enter URL → Start Analysis</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Example websites in collapsible section
        with st.expander("🌐 Example Websites to Try", expanded=False):
            example_cols = st.columns(3)
            
            with example_cols[0]:
                st.markdown("""
                <div class="info-card">
                    <h4 style="color: #dc2626; margin-bottom: 1rem;">📰 News & Media</h4>
                    <a href="https://www.bbc.com/news" target="_blank" class="article-link">BBC News</a><br>
                    <a href="https://www.cnn.com" target="_blank" class="article-link">CNN</a><br>
                    <a href="https://www.reuters.com" target="_blank" class="article-link">Reuters</a><br>
                    <a href="https://www.npr.org" target="_blank" class="article-link">NPR</a>
                </div>
                """, unsafe_allow_html=True)
            
            with example_cols[1]:
                st.markdown("""
                <div class="info-card">
                    <h4 style="color: #2563eb; margin-bottom: 1rem;">💻 Technology</h4>
                    <a href="https://techcrunch.com" target="_blank" class="article-link">TechCrunch</a><br>
                    <a href="https://www.wired.com" target="_blank" class="article-link">Wired</a><br>
                    <a href="https://arstechnica.com" target="_blank" class="article-link">Ars Technica</a><br>
                    <a href="https://www.theverge.com" target="_blank" class="article-link">The Verge</a>
                </div>
                """, unsafe_allow_html=True)
            
            with example_cols[2]:
                st.markdown("""
                <div class="info-card">
                    <h4 style="color: #16a34a; margin-bottom: 1rem;">🏥 Health & Wellness</h4>
                    <a href="https://www.healthline.com" target="_blank" class="article-link">Healthline</a><br>
                    <a href="https://www.webmd.com" target="_blank" class="article-link">WebMD</a><br>
                    <a href="https://www.aarp.org/health/" target="_blank" class="article-link">AARP Health</a><br>
                    <a href="https://www.mayoclinic.org" target="_blank" class="article-link">Mayo Clinic</a>
                </div>
                """, unsafe_allow_html=True)
        
        return
    
    # Analysis section
    st.markdown("## 🔍 Analysis Configuration")
    
    # Display current configuration
    config_col1, config_col2 = st.columns(2)
    
    with config_col1:
        st.markdown(f"""
        **Target Website:** {config['url']}  
        **Articles to Analyze:** {config['max_articles']}  
        **Section Restriction:** {'Yes' if config['restrict_to_section'] else 'No'}
        """)
    
    with config_col2:
        configured_providers = [k.upper() for k, v in api_keys.items() if v]
        provider_text = ', '.join(configured_providers) if configured_providers else 'Keyword Extraction Only'
        st.markdown(f"""
        **LLM Providers:** {provider_text}  
        **Request Delay:** {config['request_delay']}s  
        **Timeout:** {config['timeout']}s
        """)
    
    # Start analysis button (either from main button or sidebar)
    main_button_clicked = getattr(st.session_state, 'start_analysis_main', False)
    sidebar_button_clicked = st.button("🚀 Start Analysis", type="primary", use_container_width=True)
    
    if main_button_clicked or sidebar_button_clicked:
        # Reset the main button state
        if main_button_clicked:
            st.session_state.start_analysis_main = False
        if not config['url'].startswith(('http://', 'https://')):
            st.error("Please enter a valid URL starting with http:// or https://")
            return
        
        # Create progress indicators
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        try:
            # Setup system
            with st.spinner("Setting up analysis system..."):
                system = setup_theme_extraction_system(api_keys, config)
            
            # Run analysis with progress updates
            status_text.text("🔍 Step 1/4: Collecting article URLs...")
            progress_bar.progress(0.25)
            
            with st.spinner("Analyzing website..."):
                results = system.analyze_website(config['max_articles'])
            
            progress_bar.progress(1.0)
            status_text.text("✅ Analysis complete!")
            
            # Store results in session state
            st.session_state.analysis_results = results
            st.session_state.analysis_complete = True
            
            # Success message
            st.success(f"🎉 Successfully analyzed {results.total_articles} articles!")
            
        except Exception as e:
            st.error(f"❌ Analysis failed: {str(e)}")
            st.exception(e)
            return
    
    # Display results if analysis is complete
    if st.session_state.analysis_complete and st.session_state.analysis_results:
        st.markdown("---")
        display_analysis_results(st.session_state.analysis_results)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666; margin-top: 2rem;">
        <p>🧠 Theme Extraction System | Built with Streamlit</p>
        <p>For technical support, check the <a href="https://github.com/your-repo">documentation</a></p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main() 
