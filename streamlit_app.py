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
    page_title="Universal Theme Extraction System",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #ff7f0e;
        margin-bottom: 1rem;
    }
    .info-box {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
        margin: 1rem 0;
    }
    .success-box {
        background-color: #d4edda;
        color: #155724;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #28a745;
        margin: 1rem 0;
    }
    .warning-box {
        background-color: #fff3cd;
        color: #856404;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #ffc107;
        margin: 1rem 0;
    }
    .error-box {
        background-color: #f8d7da;
        color: #721c24;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #dc3545;
        margin: 1rem 0;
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
    with st.sidebar.expander("📋 How to Get API Keys"):
        st.markdown("""
        **🔵 OpenAI (Best Quality)**
        - Visit: [OpenAI API Keys](https://platform.openai.com/api-keys)
        - Sign up → Create new secret key
        - ⚠️ Requires payment method
        
        **🟢 Google Gemini (Free Tier)**
        - Visit: [Google AI Studio](https://aistudio.google.com/app/apikey)
        - Sign in → Create API Key
        - ✅ Generous free tier
        
        **🟡 OpenRouter (Open Source)**
        - Visit: [OpenRouter Keys](https://openrouter.ai/keys)
        - Sign up → Create Key
        - 💰 Pay-per-use pricing
        """)
    
    return api_keys

def create_configuration_sidebar():
    """Create sidebar for analysis configuration"""
    st.sidebar.markdown("## ⚙️ Analysis Configuration")
    
    # Website URL
    url = st.sidebar.text_input(
        "Website URL",
        placeholder="https://www.example.com",
        help="Enter the website URL you want to analyze"
    )
    
    # Number of articles
    max_articles = st.sidebar.slider(
        "Number of Articles",
        min_value=5,
        max_value=100,
        value=25,
        step=5,
        help="Number of articles to analyze (more articles = longer processing time)"
    )
    
    # Link scope
    restrict_to_section = st.sidebar.checkbox(
        "Restrict to Section Only",
        value=False,
        help="Only analyze articles from the same URL path/section"
    )
    
    # Advanced options
    with st.sidebar.expander("🔧 Advanced Options"):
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
        'url': url,
        'max_articles': max_articles,
        'restrict_to_section': restrict_to_section,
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
    
    # Update configuration
    system.config['target_website']['base_url'] = config['url']
    system.config['target_website']['max_articles'] = config['max_articles']
    system.config['target_website']['request_delay'] = config['request_delay']
    system.config['target_website']['timeout'] = config['timeout']
    system.config['target_website']['restrict_to_section'] = config['restrict_to_section']
    system.config['article_filtering']['min_content_length'] = config['min_content_length']
    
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
    if not results or not results.get('theme_analysis'):
        return None
    
    theme_data = results['theme_analysis']
    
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
    if not results or not results.get('articles'):
        return None
    
    # Collect all themes
    all_themes = []
    for article in results['articles']:
        if article.get('themes'):
            all_themes.extend(article['themes'])
    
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
        st.metric("Total Articles", results.get('total_articles', 0))
    
    with col2:
        successful_articles = len([a for a in results.get('articles', []) if a.get('themes')])
        st.metric("Successful Extractions", successful_articles)
    
    with col3:
        if results.get('theme_analysis', {}).get('top_themes'):
            unique_themes = len(results['theme_analysis']['top_themes'])
            st.metric("Unique Themes", unique_themes)
    
    with col4:
        articles = results.get('articles', [])
        if articles:
            avg_word_count = sum(a.get('word_count', 0) for a in articles) / len(articles)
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
    articles_with_themes = [a for a in results.get('articles', []) if a.get('themes')]
    
    if articles_with_themes:
        # Create DataFrame for display
        df_data = []
        for article in articles_with_themes:
            df_data.append({
                'Title': article.get('title', 'N/A')[:100] + '...' if len(article.get('title', '')) > 100 else article.get('title', 'N/A'),
                'Themes': ', '.join(article.get('themes', [])),
                'Word Count': article.get('word_count', 0),
                'URL': article.get('url', 'N/A')
            })
        
        df = pd.DataFrame(df_data)
        st.dataframe(df, use_container_width=True)
        
        # Download options
        st.markdown("## 💾 Download Results")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # JSON download
            json_data = json.dumps(results, indent=2, ensure_ascii=False)
            st.download_button(
                label="📄 Download JSON",
                data=json_data,
                file_name=f"theme_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )
        
        with col2:
            # CSV download
            csv_data = df.to_csv(index=False)
            st.download_button(
                label="📊 Download CSV",
                data=csv_data,
                file_name=f"theme_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
    else:
        st.warning("No articles with extracted themes found")

def main():
    """Main Streamlit application"""
    initialize_session_state()
    
    # Header
    st.markdown('<h1 class="main-header">🧠 Universal Theme Extraction System</h1>', unsafe_allow_html=True)
    st.markdown('<p style="text-align: center; font-size: 1.2rem; color: #666;">Extract key themes from any website using AI-powered analysis</p>', unsafe_allow_html=True)
    
    # Show system status
    if not ADVANCED_ANALYTICS_AVAILABLE or not ADVANCED_CLUSTERING_AVAILABLE:
        st.info("ℹ️ Running in streamlined mode - some advanced features are disabled for better compatibility")
    
    # Sidebar configuration
    api_keys = create_api_key_sidebar()
    config = create_configuration_sidebar()
    
    # Main content area
    if not config['url']:
        st.markdown("""
        <div class="info-box">
            <h3>🚀 Getting Started</h3>
            <p>Welcome to the Universal Theme Extraction System! This tool analyzes articles from any website and extracts key themes using advanced AI.</p>
            <p><strong>To get started:</strong></p>
            <ol>
                <li>Enter at least one API key in the sidebar (optional but recommended)</li>
                <li>Enter a website URL to analyze</li>
                <li>Configure your analysis settings</li>
                <li>Click "Start Analysis" to begin</li>
            </ol>
        </div>
        """, unsafe_allow_html=True)
        
        # Example websites
        st.markdown("### 🌐 Example Websites to Try")
        
        example_cols = st.columns(3)
        
        with example_cols[0]:
            st.markdown("""
            **📰 News**
            - https://www.bbc.com/news
            - https://www.cnn.com
            - https://www.reuters.com
            """)
        
        with example_cols[1]:
            st.markdown("""
            **💻 Technology**
            - https://techcrunch.com
            - https://www.wired.com
            - https://arstechnica.com
            """)
        
        with example_cols[2]:
            st.markdown("""
            **🏥 Health**
            - https://www.healthline.com
            - https://www.webmd.com
            - https://www.aarp.org/health/
            """)
        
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
    
    # Start analysis button
    if st.button("🚀 Start Analysis", type="primary", use_container_width=True):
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
                results = system.analyze_website()
            
            progress_bar.progress(1.0)
            status_text.text("✅ Analysis complete!")
            
            # Store results in session state
            st.session_state.analysis_results = results
            st.session_state.analysis_complete = True
            
            # Success message
            st.success(f"🎉 Successfully analyzed {results.get('total_articles', 0)} articles!")
            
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
        <p>🧠 Universal Theme Extraction System | Built with Streamlit</p>
        <p>For technical support, check the <a href="https://github.com/your-repo">documentation</a></p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main() 
