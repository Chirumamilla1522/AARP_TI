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
    page_title="AI Theme Extraction Platform",
    page_icon="⚡",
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
    st.sidebar.markdown("""
    <div class="section-header">
        <div class="section-icon" style="background: linear-gradient(135deg, #f59e0b, #d97706);">
            KEY
        </div>
        <div>
            <div class="section-title" style="font-size: 1.1rem;">API Configuration</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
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
        st.sidebar.markdown(f"""
        <div class="status-card success" style="margin: 0.5rem 0; padding: 0.75rem;">
            <strong>Active Providers:</strong> {', '.join(configured_keys).upper()}
        </div>
        """, unsafe_allow_html=True)
    else:
        st.sidebar.markdown("""
        <div class="status-card warning" style="margin: 0.5rem 0; padding: 0.75rem;">
            <strong>No API keys configured.</strong> Will use keyword extraction mode.
        </div>
        """, unsafe_allow_html=True)
    
    # API Key Information
    with st.sidebar.expander("API Key Setup Guide", expanded=False):
        st.markdown("""
        <div class="section-header" style="border: none; padding: 0; margin-bottom: 1rem;">
            <div class="section-icon" style="background: linear-gradient(135deg, #3b82f6, #1d4ed8);">
                API
            </div>
            <div>
                <div class="section-title" style="font-size: 1rem;">Get Your API Keys</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # OpenAI
        st.markdown("""
        <div style="background: linear-gradient(135deg, #dbeafe 0%, #bfdbfe 100%); padding: 1rem; border-radius: 8px; margin-bottom: 1rem;">
            <div style="display: flex; align-items: center; gap: 0.5rem; margin-bottom: 0.5rem;">
                <div class="section-icon" style="background: #1e40af; width: 1.5rem; height: 1.5rem; font-size: 0.75rem;">AI</div>
                <h5 style="color: #1e40af; margin: 0;">OpenAI (Best Quality)</h5>
            </div>
            <p style="color: #374151; font-size: 0.9rem; margin-bottom: 0.5rem;">Premium AI models with excellent results</p>
            <a href="https://platform.openai.com/api-keys" target="_blank" class="action-button" style="font-size: 0.8rem; padding: 0.5rem 1rem;">Get OpenAI API Key</a>
            <p style="color: #dc2626; font-size: 0.8rem; margin-top: 0.5rem;"><strong>Note:</strong> Requires payment method</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Gemini
        st.markdown("""
        <div style="background: linear-gradient(135deg, #dcfce7 0%, #bbf7d0 100%); padding: 1rem; border-radius: 8px; margin-bottom: 1rem;">
            <div style="display: flex; align-items: center; gap: 0.5rem; margin-bottom: 0.5rem;">
                <div class="section-icon" style="background: #166534; width: 1.5rem; height: 1.5rem; font-size: 0.75rem;">GM</div>
                <h5 style="color: #166534; margin: 0;">Google Gemini (Free Tier)</h5>
            </div>
            <p style="color: #374151; font-size: 0.9rem; margin-bottom: 0.5rem;">Fast and accurate with generous free limits</p>
            <a href="https://aistudio.google.com/app/apikey" target="_blank" class="action-button secondary" style="font-size: 0.8rem; padding: 0.5rem 1rem;">Get Gemini API Key</a>
            <p style="color: #16a34a; font-size: 0.8rem; margin-top: 0.5rem;"><strong>Free:</strong> Generous free tier available</p>
        </div>
        """, unsafe_allow_html=True)
        
        # OpenRouter
        st.markdown("""
        <div style="background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%); padding: 1rem; border-radius: 8px; margin-bottom: 1rem;">
            <div style="display: flex; align-items: center; gap: 0.5rem; margin-bottom: 0.5rem;">
                <div class="section-icon" style="background: #92400e; width: 1.5rem; height: 1.5rem; font-size: 0.75rem;">OR</div>
                <h5 style="color: #92400e; margin: 0;">OpenRouter (Open Source)</h5>
            </div>
            <p style="color: #374151; font-size: 0.9rem; margin-bottom: 0.5rem;">Access to various open-source models</p>
            <a href="https://openrouter.ai/keys" target="_blank" class="action-button" style="background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%); font-size: 0.8rem; padding: 0.5rem 1rem;">Get OpenRouter API Key</a>
            <p style="color: #d97706; font-size: 0.8rem; margin-top: 0.5rem;"><strong>Pricing:</strong> Pay-per-use pricing</p>
        </div>
        """, unsafe_allow_html=True)
    
    return api_keys

def create_simple_sidebar():
    """Create simplified sidebar with just advanced options"""
    
    # Advanced options (collapsed by default)
    with st.sidebar.expander("Advanced Configuration", expanded=False):
        st.markdown("""
        <div class="section-header" style="border: none; padding: 0; margin-bottom: 1rem;">
            <div class="section-icon" style="background: linear-gradient(135deg, #6b7280, #4b5563);">
                ADV
            </div>
            <div>
                <div class="section-title" style="font-size: 1rem;">Performance Settings</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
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

def generate_cluster_names_with_llm(clusters, api_keys):
    """Generate meaningful cluster names using LLM"""
    cluster_names = {}
    
    # Try to use available LLM providers
    for provider, key in api_keys.items():
        if not key:
            continue
            
        try:
            if provider == 'openai' and key:
                import openai
                client = openai.OpenAI(api_key=key)
                
                for cluster_id, themes in clusters.items():
                    prompt = f"""
                    Analyze these themes and create a concise, descriptive cluster name (2-4 words max):
                    Themes: {', '.join(themes[:10])}
                    
                    Requirements:
                    - Name should capture the main topic/concept
                    - Keep it short and professional
                    - Return only the cluster name, nothing else
                    """
                    
                    response = client.chat.completions.create(
                        model="gpt-3.5-turbo",
                        messages=[{"role": "user", "content": prompt}],
                        max_tokens=20,
                        temperature=0.3
                    )
                    cluster_names[cluster_id] = response.choices[0].message.content.strip()
                
                return cluster_names
                
            elif provider == 'gemini' and key:
                import google.generativeai as genai
                genai.configure(api_key=key)
                model = genai.GenerativeModel('gemini-pro')
                
                for cluster_id, themes in clusters.items():
                    prompt = f"""
                    Create a short cluster name (2-4 words) for these themes:
                    {', '.join(themes[:10])}
                    
                    Return only the cluster name.
                    """
                    
                    response = model.generate_content(prompt)
                    cluster_names[cluster_id] = response.text.strip()
                
                return cluster_names
                
            elif provider == 'openrouter' and key:
                import requests
                
                for cluster_id, themes in clusters.items():
                    prompt = f"""
                    Create a short cluster name (2-4 words) for these themes:
                    {', '.join(themes[:10])}
                    
                    Return only the cluster name.
                    """
                    
                    headers = {
                        "Authorization": f"Bearer {key}",
                        "Content-Type": "application/json"
                    }
                    
                    data = {
                        "model": "meta-llama/llama-3.3-70b-instruct:free",
                        "messages": [{"role": "user", "content": prompt}],
                        "max_tokens": 20,
                        "temperature": 0.3
                    }
                    
                    response = requests.post(
                        "https://openrouter.ai/api/v1/chat/completions",
                        headers=headers,
                        json=data,
                        timeout=30
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        cluster_names[cluster_id] = result['choices'][0]['message']['content'].strip()
                    else:
                        logger.debug(f"OpenRouter API error: {response.status_code}")
                        break  # Stop trying OpenRouter for other clusters
                
                # Only return if we successfully got names for all clusters
                if len(cluster_names) == len(clusters):
                    return cluster_names
                else:
                    cluster_names = {}  # Reset and try next provider
                
        except Exception as e:
            logger.debug(f"Failed to generate cluster names with {provider}: {e}")
            continue
    
    # Fallback to descriptive names if LLM fails
    for cluster_id, themes in clusters.items():
        if themes:
            # Create descriptive name from common words in themes
            all_words = []
            for theme in themes:
                all_words.extend(theme.lower().split())
            
            # Find most common words (excluding common words)
            from collections import Counter
            word_counts = Counter(all_words)
            common_words = {'the', 'and', 'or', 'of', 'in', 'on', 'at', 'to', 'for', 'with', 'by', 'from', 'a', 'an', 'is', 'are', 'was', 'were'}
            
            # Get meaningful words
            meaningful_words = [(word, count) for word, count in word_counts.most_common(3) 
                              if word not in common_words and len(word) > 2]
            
            if meaningful_words:
                cluster_name = " & ".join([word.capitalize() for word, _ in meaningful_words[:2]])
                cluster_names[cluster_id] = f"{cluster_name} Topics"
            else:
                cluster_names[cluster_id] = f"Theme Group {cluster_id + 1}"
        else:
            cluster_names[cluster_id] = f"Empty Cluster {cluster_id}"
    
    return cluster_names

def create_theme_clustering_analysis(results, api_keys):
    """Perform theme clustering analysis - cluster the THEMES, not articles"""
    if not results or not results.articles:
        return None
    
    # Collect all themes first
    from collections import Counter
    all_themes = []
    for article in results.articles:
        if article.themes:
            all_themes.extend(article.themes)
    
    theme_counts = Counter(all_themes)
    unique_themes = list(set(all_themes))
    
    if len(unique_themes) < 5:
        return None
    
    try:
        # Use advanced clustering to cluster the THEMES themselves
        from advanced_clustering import AdvancedContentClustering
        
        # Initialize advanced clustering
        advanced_clustering = AdvancedContentClustering({})
        
        # Create theme documents for clustering (each theme becomes a "document")
        theme_docs = []
        for theme in unique_themes:
            theme_docs.append({
                'title': theme,
                'themes': [theme],  # Each theme clusters itself
                'content': theme,   # Use theme text as content
                'url': f"theme_{theme}",
                'category': '',
                'word_count': len(theme.split()),
                'publish_date': ''
            })
        
        # Calculate optimal number of clusters based on theme count
        n_themes = len(unique_themes)
        if n_themes < 6:
            optimal_clusters = max(2, n_themes // 2)
        elif n_themes < 15:
            optimal_clusters = max(3, n_themes // 3)
        elif n_themes < 30:
            optimal_clusters = max(5, n_themes // 4)
        else:
            optimal_clusters = max(8, min(15, n_themes // 4))
        
        # Run clustering on theme documents with optimal cluster count
        # Since run_comprehensive_analysis uses default n_clusters=5, we'll call hierarchical_clustering directly
        df = advanced_clustering.prepare_data(theme_docs)
        embeddings = advanced_clustering.generate_embeddings(df['content'].tolist())
        hierarchical_results = advanced_clustering.hierarchical_clustering(embeddings, n_clusters=optimal_clusters)
        
        clustering_results = {
            'clustering': {
                'hierarchical': hierarchical_results
            },
            'metadata': {
                'n_articles': len(theme_docs),
                'analysis_timestamp': 'theme_clustering',
                'embedding_dimension': embeddings.shape[1] if embeddings.size > 0 else 0
            }
        }
        
        if clustering_results and 'clustering' in clustering_results:
            clustering_data = clustering_results.get('clustering', {})
            
            if 'hierarchical' in clustering_data:
                hier_data = clustering_data['hierarchical']
                cluster_labels = hier_data.get('cluster_labels', [])
                
                # Convert labels to actual theme clusters
                clusters = {}
                for i, label in enumerate(cluster_labels):
                    if i < len(unique_themes):
                        theme = unique_themes[i]
                        if label not in clusters:
                            clusters[label] = []
                        clusters[label].append(theme)
                
                # Generate cluster names using LLM
                cluster_names = generate_cluster_names_with_llm(clusters, api_keys)
                
                return {
                    'clusters': clusters,
                    'cluster_names': cluster_names,
                    'theme_counts': theme_counts,
                    'n_clusters': len(clusters),
                    'clustering_method': 'Hierarchical (Advanced)',
                    'advanced_metrics': {
                        'total_themes': len(unique_themes),
                        'outliers': 0,
                        'largest_cluster': max(len(themes) for themes in clusters.values()) if clusters else 0,
                        'smallest_cluster': min(len(themes) for themes in clusters.values()) if clusters else 0
                    }
                }
        
        # If advanced clustering fails, fall back to simple
        return create_simple_theme_clustering(results, api_keys)
        
    except ImportError:
        logger.warning("Advanced clustering not available, falling back to simple K-means")
        return create_simple_theme_clustering(results, api_keys)
    except Exception as e:
        logger.error(f"Advanced clustering failed: {e}")
        return create_simple_theme_clustering(results, api_keys)


def create_simple_theme_clustering(results, api_keys):
    """Simple K-means clustering fallback"""
    if not results or not results.articles:
        return None
    
    # Collect all themes and their associated articles
    all_themes = []
    theme_articles = {}
    
    for article in results.articles:
        if article.themes:
            for theme in article.themes:
                all_themes.append(theme)
                if theme not in theme_articles:
                    theme_articles[theme] = []
                theme_articles[theme].append(article.title)
    
    if len(all_themes) < 5:  # Need minimum themes for clustering
        return None
    
    try:
        # Perform K-means clustering on themes
        from collections import Counter
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.cluster import KMeans
        import numpy as np
        
        # Get unique themes with their frequencies
        theme_counts = Counter(all_themes)
        unique_themes = list(theme_counts.keys())
        
        if len(unique_themes) < 3:
            return None
        
        # Create TF-IDF vectors for themes
        vectorizer = TfidfVectorizer(stop_words='english', max_features=100)
        theme_vectors = vectorizer.fit_transform(unique_themes)
        
        # Intelligent dynamic cluster count based on theme count
        if len(unique_themes) < 6:
            n_clusters = max(2, len(unique_themes) // 2)
        elif len(unique_themes) < 15:
            n_clusters = max(3, len(unique_themes) // 3)
        elif len(unique_themes) < 30:
            n_clusters = max(5, len(unique_themes) // 4)
        else:
            # For large theme sets (like your 50 themes), use more clusters
            n_clusters = max(8, min(15, len(unique_themes) // 4))
        
        # Perform clustering
        kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        cluster_labels = kmeans.fit_predict(theme_vectors)
        
        # Group themes by clusters
        clusters = {}
        for theme, label in zip(unique_themes, cluster_labels):
            if label not in clusters:
                clusters[label] = []
            clusters[label].append(theme)
        
        # Generate cluster names using LLM
        cluster_names = generate_cluster_names_with_llm(clusters, api_keys)
        
        return {
            'clusters': clusters,
            'cluster_names': cluster_names,
            'theme_counts': theme_counts,
            'n_clusters': n_clusters,
            'clustering_method': 'K-means (Simple)',
            'advanced_metrics': {
                'total_themes': len(unique_themes),
                'outliers': 0,
                'largest_cluster': max(len(themes) for themes in clusters.values()) if clusters else 0,
                'smallest_cluster': min(len(themes) for themes in clusters.values()) if clusters else 0
            }
        }
        
    except Exception as e:
        logger.error(f"Theme clustering failed: {e}")
        return None

def create_theme_network_visualization(results):
    """Create theme network visualization using the EXACT same method as advanced clustering system"""
    if not results or not results.articles:
        return None
    
    try:
        # Use the EXACT same approach as advanced_clustering.py
        from advanced_clustering import AdvancedContentClustering
        import networkx as nx
        
        # Convert articles to dict format (same as clustering)
        articles_dict = []
        for article in results.articles:
            articles_dict.append({
                'title': article.title,
                'themes': article.themes or [],
                'url': article.url,
                'content': getattr(article, 'content', ''),
                'category': getattr(article, 'category', ''),
                'word_count': getattr(article, 'word_count', 0),
                'publish_date': getattr(article, 'publish_date', '')
            })
        
        if len(articles_dict) < 2:
            return None
        
        # Initialize advanced clustering
        advanced_clustering = AdvancedContentClustering({})
        
        # Build knowledge graph using the EXACT same method
        G = advanced_clustering.build_knowledge_graph(articles_dict)
        
        if not G or G.number_of_nodes() == 0:
            return None
        
        # Extract only theme nodes for visualization (filter out article nodes)
        theme_nodes = [node for node, data in G.nodes(data=True) if data.get('type') == 'theme']
        
        if len(theme_nodes) < 2:
            return None
        
        # Create subgraph with only themes and their connections
        theme_subgraph = G.subgraph(theme_nodes).copy()
        
        # Create interactive plot using Plotly (same style as before but with real network data)
        pos = nx.spring_layout(theme_subgraph, k=2, iterations=100) if len(theme_subgraph.edges()) > 0 else nx.circular_layout(theme_subgraph)
        
        # Prepare edge traces
        edge_x = []
        edge_y = []
        edge_weights = []
        
        for edge in theme_subgraph.edges(data=True):
            x0, y0 = pos[edge[0]]
            x1, y1 = pos[edge[1]]
            edge_x.extend([x0, x1, None])
            edge_y.extend([y0, y1, None])
            edge_weights.append(edge[2].get('weight', 1))
        
        edge_trace = go.Scatter(
            x=edge_x, y=edge_y,
            line=dict(width=2, color='lightgray'),
            hoverinfo='none',
            mode='lines'
        )
        
        # Prepare node traces
        node_x = []
        node_y = []
        node_text = []
        node_sizes = []
        node_colors = []
        hover_text = []
        
        # Count theme frequencies from original articles
        from collections import Counter
        all_themes = []
        for article in results.articles:
            if article.themes:
                all_themes.extend(article.themes)
        theme_counts = Counter(all_themes)
        
        for node in theme_subgraph.nodes():
            x, y = pos[node]
            node_x.append(x)
            node_y.append(y)
            node_text.append(node[:20] + "..." if len(node) > 20 else node)
            
            # Get theme frequency
            theme_frequency = theme_counts.get(node, 1)
            node_sizes.append(max(20, min(60, theme_frequency * 8)))
            
            # Color nodes based on connectivity
            connections = len(list(theme_subgraph.neighbors(node)))
            if connections == 0:
                node_colors.append('lightcoral')  # Isolated themes
            elif connections <= 2:
                node_colors.append('lightblue')   # Lightly connected
            else:
                node_colors.append('darkblue')    # Highly connected
            
            hover_text.append(f"{node}<br>Frequency: {theme_frequency}<br>Connections: {connections}")
        
        node_trace = go.Scatter(
            x=node_x, y=node_y,
            mode='markers+text',
            hoverinfo='text',
            hovertext=hover_text,
            text=node_text,
            textposition="middle center",
            textfont=dict(size=10),
            marker=dict(
                size=node_sizes,
                color=node_colors,
                line=dict(width=2, color='white'),
                opacity=0.8
            )
        )
        
        # Calculate network metrics for LLM description
        network_metrics = {
            'total_nodes': len(theme_subgraph.nodes()),
            'total_edges': len(theme_subgraph.edges()),
            'density': nx.density(theme_subgraph),
            'connected_components': nx.number_connected_components(theme_subgraph),
            'average_clustering': nx.average_clustering(theme_subgraph),
            'most_connected_themes': sorted([(node, len(list(theme_subgraph.neighbors(node)))) 
                                           for node in theme_subgraph.nodes()], 
                                          key=lambda x: x[1], reverse=True)[:5]
        }
        
        # Create figure
        fig = go.Figure(data=[edge_trace, node_trace] if len(theme_subgraph.edges()) > 0 else [node_trace],
                       layout=go.Layout(
                        title='Theme Network Analysis (Knowledge Graph)',
                        titlefont_size=16,
                        showlegend=False,
                        hovermode='closest',
                        margin=dict(b=20,l=5,r=5,t=40),
                        annotations=[ dict(
                            text=f"Nodes: {network_metrics['total_nodes']} | Connections: {network_metrics['total_edges']} | Components: {network_metrics['connected_components']}",
                            showarrow=False,
                            xref="paper", yref="paper",
                            x=0.005, y=-0.002 ) ],
                        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False))
                        )
        
        # Add network metrics for LLM analysis
        fig.network_metrics = network_metrics
        fig.graph_data = theme_subgraph
        
        return fig
        
    except ImportError:
        logger.warning("Advanced clustering not available, falling back to simple network")
        return create_simple_theme_network(results)
    except Exception as e:
        logger.error(f"Advanced network creation failed: {e}")
        return create_simple_theme_network(results)


def create_simple_theme_network(results):
    """Simple theme network fallback (original implementation)"""
    if not results or not results.articles:
        return None
    
    try:
        import networkx as nx
        from collections import defaultdict, Counter
        
        # Build theme co-occurrence network
        theme_pairs = defaultdict(int)
        theme_counts = Counter()
        
        for article in results.articles:
            if article.themes and len(article.themes) > 1:
                themes = article.themes
                theme_counts.update(themes)
                
                # Create pairs from themes in same article
                for i, theme1 in enumerate(themes):
                    for theme2 in themes[i+1:]:
                        pair = tuple(sorted([theme1, theme2]))
                        theme_pairs[pair] += 1
        
        # If no co-occurrences, try semantic similarity approach
        if not theme_pairs and theme_counts:
            return create_semantic_theme_network(theme_counts)
        
        # Create network graph
        G = nx.Graph()
        
        # Add nodes (themes) with sizes based on frequency
        for theme, count in theme_counts.items():
            G.add_node(theme, size=count)
        
        # Add edges (co-occurrences) with weights - lowered threshold
        min_weight = 1 if len(theme_pairs) > 20 else 1  # Include single co-occurrences
        for (theme1, theme2), weight in theme_pairs.items():
            if weight >= min_weight:
                G.add_edge(theme1, theme2, weight=weight)
        
        # If still too few connections, add most frequent themes without connections
        if len(G.edges()) < 3:
            # Add top themes as isolated nodes for visualization
            top_themes = theme_counts.most_common(min(15, len(theme_counts)))
            for theme, count in top_themes:
                if theme not in G.nodes():
                    G.add_node(theme, size=count)
        
        if len(G.nodes()) < 2:
            return None
        
        # Create interactive plot using Plotly
        pos = nx.spring_layout(G, k=2, iterations=100) if len(G.edges()) > 0 else nx.circular_layout(G)
        
        # Prepare edge traces
        edge_x = []
        edge_y = []
        
        for edge in G.edges():
            x0, y0 = pos[edge[0]]
            x1, y1 = pos[edge[1]]
            edge_x.extend([x0, x1, None])
            edge_y.extend([y0, y1, None])
        
        edge_trace = go.Scatter(
            x=edge_x, y=edge_y,
            line=dict(width=2, color='lightgray'),
            hoverinfo='none',
            mode='lines'
        )
        
        # Prepare node traces
        node_x = []
        node_y = []
        node_text = []
        node_sizes = []
        node_colors = []
        hover_text = []
        
        for node in G.nodes():
            x, y = pos[node]
            node_x.append(x)
            node_y.append(y)
            node_text.append(node[:20] + "..." if len(node) > 20 else node)
            node_size = G.nodes[node]['size']
            node_sizes.append(max(20, min(60, node_size * 8)))
            
            # Color nodes based on connectivity
            connections = len(list(G.neighbors(node)))
            if connections == 0:
                node_colors.append('lightcoral')  # Isolated themes
            elif connections <= 2:
                node_colors.append('lightblue')   # Lightly connected
            else:
                node_colors.append('darkblue')    # Highly connected
            
            hover_text.append(f"{node}<br>Frequency: {node_size}<br>Connections: {connections}")
        
        node_trace = go.Scatter(
            x=node_x, y=node_y,
            mode='markers+text',
            hoverinfo='text',
            hovertext=hover_text,
            text=node_text,
            textposition="middle center",
            textfont=dict(size=10),
            marker=dict(
                size=node_sizes,
                color=node_colors,
                line=dict(width=2, color='white'),
                opacity=0.8
            )
        )
        
        # Create figure
        connection_type = "co-occurrence" if len(G.edges()) > 0 else "frequency-based"
        fig = go.Figure(data=[edge_trace, node_trace] if len(G.edges()) > 0 else [node_trace],
                       layout=go.Layout(
                        title=f'Theme Network Analysis ({connection_type})',
                        titlefont_size=16,
                        showlegend=False,
                        hovermode='closest',
                        margin=dict(b=20,l=5,r=5,t=40),
                        annotations=[ dict(
                            text=f"Total themes: {len(G.nodes())} | Connections: {len(G.edges())} | Colors: coral=isolated, blue=connected",
                            showarrow=False,
                            xref="paper", yref="paper",
                            x=0.005, y=-0.002 ) ],
                        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False))
                        )
        
        return fig
        
    except Exception as e:
        logger.error(f"Simple theme network creation failed: {e}")
        return None


def create_semantic_theme_network(theme_counts):
    """Create theme network based on semantic similarity when co-occurrence data is sparse"""
    try:
        import networkx as nx
        from difflib import SequenceMatcher
        
        themes = list(theme_counts.keys())
        if len(themes) < 2:
            return None
        
        # Create graph with similarity-based connections
        G = nx.Graph()
        
        # Add nodes
        for theme, count in theme_counts.items():
            G.add_node(theme, size=count)
        
        # Add edges based on text similarity
        for i, theme1 in enumerate(themes):
            for theme2 in themes[i+1:]:
                # Calculate similarity (simple word overlap)
                words1 = set(theme1.lower().split())
                words2 = set(theme2.lower().split())
                similarity = len(words1.intersection(words2)) / max(len(words1), len(words2))
                
                # Add edge if themes share significant words
                if similarity > 0.2:  # 20% word overlap
                    G.add_edge(theme1, theme2, weight=similarity)
        
        # Use circular layout for better readability
        pos = nx.circular_layout(G)
        
        # Create visualization similar to co-occurrence network
        edge_x, edge_y = [], []
        for edge in G.edges():
            x0, y0 = pos[edge[0]]
            x1, y1 = pos[edge[1]]
            edge_x.extend([x0, x1, None])
            edge_y.extend([y0, y1, None])
        
        edge_trace = go.Scatter(
            x=edge_x, y=edge_y,
            line=dict(width=1, color='lightgray'),
            hoverinfo='none',
            mode='lines'
        )
        
        # Node traces
        node_x, node_y, node_text, node_sizes = [], [], [], []
        hover_text = []
        
        for node in G.nodes():
            x, y = pos[node]
            node_x.append(x)
            node_y.append(y)
            node_text.append(node[:15] + "..." if len(node) > 15 else node)
            node_size = G.nodes[node]['size']
            node_sizes.append(max(15, min(50, node_size * 6)))
            hover_text.append(f"{node}<br>Frequency: {node_size}")
        
        node_trace = go.Scatter(
            x=node_x, y=node_y,
            mode='markers+text',
            hoverinfo='text',
            hovertext=hover_text,
            text=node_text,
            textposition="middle center",
            textfont=dict(size=8),
            marker=dict(
                size=node_sizes,
                color='lightgreen',
                line=dict(width=1, color='darkgreen'),
                opacity=0.7
            )
        )
        
        fig = go.Figure(data=[edge_trace, node_trace] if len(G.edges()) > 0 else [node_trace],
                       layout=go.Layout(
                        title='Theme Network Analysis (semantic similarity)',
                        titlefont_size=16,
                        showlegend=False,
                        hovermode='closest',
                        margin=dict(b=20,l=5,r=5,t=40),
                        annotations=[ dict(
                            text=f"Semantic connections based on word overlap | Themes: {len(G.nodes())}",
                            showarrow=False,
                            xref="paper", yref="paper",
                            x=0.005, y=-0.002 ) ],
                        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False))
                        )
        
        return fig
        
    except Exception as e:
        logger.error(f"Semantic theme network creation failed: {e}")
        return None


def generate_network_description_with_llm(network_metrics, api_keys):
    """Generate meaningful network description using LLM"""
    if not network_metrics:
        return "Network analysis completed."
    
    # Try to use available LLM providers
    for provider, key in api_keys.items():
        if not key:
            continue
            
        try:
            most_connected = network_metrics.get('most_connected_themes', [])
            top_connections = [f"{theme} ({connections} connections)" for theme, connections in most_connected[:3]]
            
            prompt = f"""
            Analyze this theme network and provide a brief executive summary (2-3 sentences):
            
            Network Statistics:
            - Total themes: {network_metrics['total_nodes']}
            - Connections: {network_metrics['total_edges']}
            - Network density: {network_metrics['density']:.3f}
            - Connected groups: {network_metrics['connected_components']}
            - Most connected themes: {', '.join(top_connections)}
            
            Provide insights about:
            1. How connected/fragmented the content topics are
            2. What this suggests about content structure
            3. Key theme relationships
            
            Keep it concise and business-focused.
            """
            
            if provider == 'openai' and key:
                import openai
                client = openai.OpenAI(api_key=key)
                
                response = client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=150,
                    temperature=0.3
                )
                return response.choices[0].message.content.strip()
                
            elif provider == 'gemini' and key:
                import google.generativeai as genai
                genai.configure(api_key=key)
                model = genai.GenerativeModel('gemini-pro')
                
                response = model.generate_content(prompt)
                return response.text.strip()
                
            elif provider == 'openrouter' and key:
                import requests
                
                headers = {
                    "Authorization": f"Bearer {key}",
                    "Content-Type": "application/json"
                }
                
                data = {
                    "model": "meta-llama/llama-3.3-70b-instruct:free",
                    "messages": [{"role": "user", "content": prompt}],
                    "max_tokens": 150,
                    "temperature": 0.3
                }
                
                response = requests.post(
                    "https://openrouter.ai/api/v1/chat/completions",
                    headers=headers,
                    json=data,
                    timeout=30
                )
                
                if response.status_code == 200:
                    result = response.json()
                    return result['choices'][0]['message']['content'].strip()
                else:
                    logger.debug(f"OpenRouter API error for network description: {response.status_code}")
                
        except Exception as e:
            logger.debug(f"Failed to generate network description with {provider}: {e}")
            continue
    
    # Fallback description
    density_desc = "highly interconnected" if network_metrics['density'] > 0.3 else "moderately connected" if network_metrics['density'] > 0.1 else "loosely connected"
    
    return f"""
    Network analysis reveals {network_metrics['total_nodes']} themes with {network_metrics['total_edges']} connections, 
    indicating a {density_desc} content structure across {network_metrics['connected_components']} topic groups.
    """

def display_analysis_results(results):
    """Display comprehensive analysis results"""
    if not results:
        st.error("No results to display")
        return
    
    # Summary statistics
    st.markdown("""
    <div class="section-container">
        <div class="section-header">
            <div class="section-icon" style="background: linear-gradient(135deg, #3b82f6, #1d4ed8);">
                STATS
            </div>
            <div>
                <div class="section-title">Analysis Summary</div>
                <div class="section-description">Overview of extraction results and key metrics</div>
            </div>
        </div>
        <div class="metrics-grid">
    """, unsafe_allow_html=True)
    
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
    
    st.markdown("</div></div>", unsafe_allow_html=True)
    
    # Theme analysis chart
    st.markdown("""
    <div class="section-container">
        <div class="section-header">
            <div class="section-icon" style="background: linear-gradient(135deg, #10b981, #059669);">
                CHART
            </div>
            <div>
                <div class="section-title">Theme Analysis</div>
                <div class="section-description">Visual representation of theme frequency and distribution</div>
            </div>
        </div>
    """, unsafe_allow_html=True)
    
    chart = create_theme_analysis_charts(results)
    if chart:
        st.plotly_chart(chart, use_container_width=True)
    else:
        st.info("No theme data available for visualization")
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    # Word cloud
    st.markdown("""
    <div class="section-container">
        <div class="section-header">
            <div class="section-icon" style="background: linear-gradient(135deg, #8b5cf6, #7c3aed);">
                CLOUD
            </div>
            <div>
                <div class="section-title">Theme Word Cloud</div>
                <div class="section-description">Visual word cloud of extracted themes</div>
            </div>
        </div>
    """, unsafe_allow_html=True)
    
    word_cloud_img = create_word_cloud(results)
    if word_cloud_img:
        st.image(word_cloud_img, use_column_width=True)
    else:
        st.info("No themes available for word cloud generation")
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    # Theme clustering analysis
    st.markdown("""
    <div class="section-container">
        <div class="section-header">
            <div class="section-icon" style="background: linear-gradient(135deg, #f59e0b, #d97706);">
                CLUSTER
            </div>
            <div>
                <div class="section-title">Theme Clustering Analysis</div>
                <div class="section-description">AI-powered grouping and categorization of themes</div>
            </div>
        </div>
    """, unsafe_allow_html=True)
    
    # We need to pass api_keys to the display function, so let's get them from session state
    api_keys = getattr(st.session_state, 'api_keys', {})
    clustering_results = create_theme_clustering_analysis(results, api_keys)
    
    if clustering_results:
        # Debug: Check if clusters have content
        total_clustered_themes = sum(len(themes) for themes in clustering_results['clusters'].values())
        
        if total_clustered_themes == 0:
            st.warning("Clusters were created but contain no themes. This might be a data processing issue.")
            st.markdown("**Debug Info:**")
            st.write(f"- Number of clusters: {len(clustering_results['clusters'])}")
            st.write(f"- Total unique themes available: {len(clustering_results['theme_counts'])}")
            st.write(f"- Cluster IDs: {list(clustering_results['clusters'].keys())}")
        else:
            st.markdown("**AI-Generated Cluster Names:**")
            
            # Display clusters with LLM-generated names
            for cluster_id, themes in clustering_results['clusters'].items():
                cluster_name = clustering_results['cluster_names'].get(cluster_id, f"Cluster {cluster_id}")
                
                with st.expander(f"{cluster_name} ({len(themes)} themes)", expanded=False):
                    st.markdown("**Themes in this cluster:**")
                    for theme in themes:
                        frequency = clustering_results['theme_counts'][theme]
                        st.markdown(f"• {theme} (appears {frequency} times)")
        
        # Summary metrics with advanced clustering info
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Number of Clusters", clustering_results['n_clusters'])
        with col2:
            st.metric("Total Unique Themes", len(clustering_results['theme_counts']))
        with col3:
            avg_themes_per_cluster = len(clustering_results['theme_counts']) / clustering_results['n_clusters']
            st.metric("Avg Themes/Cluster", f"{avg_themes_per_cluster:.1f}")
        with col4:
            clustering_method = clustering_results.get('clustering_method', 'K-means')
            st.metric("Clustering Method", clustering_method)
        
        # Advanced clustering metrics
        if clustering_results.get('advanced_metrics'):
            metrics = clustering_results['advanced_metrics']
            if metrics.get('outliers', 0) > 0:
                st.warning(f"**Outlier Detection**: {metrics['outliers']} themes identified as outliers (unique/noise)")
            
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Largest Cluster", f"{metrics.get('largest_cluster', 0)} themes")
            with col2:
                st.metric("Smallest Cluster", f"{metrics.get('smallest_cluster', 0)} themes")
        
        # Explain clustering strategy
        total_themes = len(clustering_results['theme_counts'])
        clustering_method = clustering_results.get('clustering_method', 'K-means')
        
        if clustering_method == "DBSCAN":
            st.success(f"""
            **DBSCAN Advanced Clustering** 
            
            With {total_themes} unique themes, the system used density-based clustering to automatically 
            discover {clustering_results['n_clusters']} natural theme clusters. DBSCAN excels at finding 
            clusters of varying shapes and identifying outliers.
            """)
        elif clustering_method == "Spectral":
            st.info(f"""
            **Spectral Clustering Applied** 
            
            Used spectral clustering to find {clustering_results['n_clusters']} clusters by analyzing 
            the relationships between {total_themes} themes. This method excels at complex, non-linear patterns.
            """)
        elif clustering_method == "Hierarchical":
            st.info(f"""
            **Hierarchical Clustering Applied** 
            
            Built a hierarchy of {clustering_results['n_clusters']} clusters from {total_themes} themes, 
            showing natural groupings at different levels of granularity.
            """)
    else:
        st.info("Not enough themes for clustering analysis (minimum 5 required)")
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    # Detailed results
    st.markdown("""
    <div class="section-container">
        <div class="section-header">
            <div class="section-icon" style="background: linear-gradient(135deg, #ef4444, #dc2626);">
                DATA
            </div>
            <div>
                <div class="section-title">Detailed Results</div>
                <div class="section-description">Complete breakdown of analyzed articles and extracted themes</div>
            </div>
        </div>
    """, unsafe_allow_html=True)
    
    # Articles with themes
    articles_with_themes = [a for a in results.articles if a.themes]
    
    if articles_with_themes:
        st.markdown('<h4 style="color: var(--gray-800); margin-bottom: 1rem;">Analyzed Articles</h4>', unsafe_allow_html=True)
        
        # Display articles in a more visually appealing way
        for i, article in enumerate(articles_with_themes, 1):
            title = article.title or 'N/A'
            themes = article.themes or []
            word_count = article.word_count or 0
            url = article.url or 'N/A'
            
            # Create article card
            st.markdown(f"""
            <div class="article-card">
                <h4 class="article-title">{i}. {title}</h4>
                <div class="article-meta">
                    <span><strong>Themes:</strong> {', '.join(themes) if themes else 'No themes extracted'}</span>
                    <span><strong>Word Count:</strong> {word_count:,}</span>
                </div>
                <a href="{url}" target="_blank" class="action-button outline" style="padding: 0.5rem 1rem; font-size: 0.9rem;">View Original Article</a>
            </div>
            """, unsafe_allow_html=True)
        
        # Also show as table for those who prefer it
        with st.expander("View as Table", expanded=False):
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
        st.markdown('<h4 style="color: var(--gray-800); margin-top: 2rem; margin-bottom: 1rem;">Download Results</h4>', unsafe_allow_html=True)
        
        st.markdown("""
        <div style="background: var(--gray-50); padding: 1rem; border-radius: 8px; margin-bottom: 1rem;">
            <p style="color: var(--gray-600); margin-bottom: 0;">Save your analysis results in your preferred format:</p>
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
                label="Download JSON",
                data=json_data,
                file_name=f"theme_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json",
                use_container_width=True
            )
        
        with col2:
            # CSV download
            csv_data = df.to_csv(index=False)
            st.download_button(
                label="Download CSV",
                data=csv_data,
                file_name=f"theme_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv",
                use_container_width=True
            )
    else:
        st.warning("No articles with extracted themes found")
    
    st.markdown("</div>", unsafe_allow_html=True)

def main():
    """Main Streamlit application"""
    initialize_session_state()
    
    # Modern Platform Header
    st.markdown("""
    <div class="platform-header">
        <h1 class="main-header">AI Theme Extraction Platform</h1>
        <p class="header-subtitle">Intelligent content analysis and theme discovery from any website</p>
        <div class="header-badges">
            <div class="feature-badge">
                <span style="font-weight: 600;">AI</span>
                <span>Powered</span>
            </div>
            <div class="feature-badge">
                <span style="font-weight: 600;">Multi</span>
                <span>Provider</span>
            </div>
            <div class="feature-badge">
                <span style="font-weight: 600;">Real</span>
                <span>Time</span>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Status indicator
    if not ADVANCED_ANALYTICS_AVAILABLE or not ADVANCED_CLUSTERING_AVAILABLE:
        st.markdown("""
        <div class="status-card info">
            <strong>Streamlined Mode:</strong> Running with core features for optimal performance
        </div>
        """, unsafe_allow_html=True)
    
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
    
    # Analysis Configuration Section
    st.markdown("""
    <div class="section-container">
        <div class="section-header">
            <div class="section-icon" style="background: linear-gradient(135deg, #2563eb, #3b82f6);">
                START
            </div>
            <div>
                <div class="section-title">Quick Start Analysis</div>
                <div class="section-description">Configure your analysis parameters and begin theme extraction</div>
            </div>
        </div>
    """, unsafe_allow_html=True)
    
    # URL Input Row
    st.markdown("""
    <div class="config-label">
        <div class="section-icon" style="background: linear-gradient(135deg, #10b981, #059669); width: 1.5rem; height: 1.5rem; font-size: 0.75rem;">URL</div>
        Website URL
    </div>
    """, unsafe_allow_html=True)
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
        st.markdown("**Articles:**")
        config['max_articles'] = st.selectbox(
            "Number of articles",
            options=[10, 25, 50, 100],
            index=1,
            label_visibility="collapsed"
        )
    
    with col2:
        st.markdown("**Scope:**")
        config['restrict_to_section'] = st.checkbox(
            "Section only",
            value=config.get('restrict_to_section', False),
            help="Only analyze articles from the same URL path/section"
        )
    
    with col3:
        st.markdown("**Provider:**")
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
            "Start Theme Analysis",
            use_container_width=True,
            type="primary"
        )
        
        if start_analysis:
            # Store that analysis was started from main button
            st.session_state.start_analysis_main = True
            st.rerun()
    else:
        st.markdown("---")
        st.info("Enter a website URL above to start analysis")
    
    # Close the section container
    st.markdown("</div>", unsafe_allow_html=True)
    
    # Main content area
    if not config['url']:
        st.markdown("""
        <div class="section-container">
            <div class="section-header">
                <div class="section-icon" style="background: linear-gradient(135deg, #10b981, #059669);">
                    INFO
                </div>
                <div>
                    <div class="section-title">Getting Started</div>
                    <div class="section-description">Analyze articles from any website and extract key themes using AI</div>
                </div>
            </div>
            
            <div style="text-align: center; margin: 2rem 0;">
                <div style="font-size: 1.1rem; color: var(--gray-700); margin-bottom: 1rem;">
                    <strong>Quick Steps:</strong> Add API key → Enter URL → Start Analysis
                </div>
                <div class="provider-status" style="justify-content: center;">
                    <div class="provider-chip active">AI Powered Analysis</div>
                    <div class="provider-chip active">Multi-Provider Support</div>
                    <div class="provider-chip active">Real-time Processing</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Example websites in collapsible section
        with st.expander("Example Websites to Try", expanded=False):
            st.markdown("""
            <div class="section-header" style="border: none; padding: 0; margin-bottom: 1.5rem;">
                <div class="section-icon" style="background: linear-gradient(135deg, #f59e0b, #d97706);">
                    WEB
                </div>
                <div>
                    <div class="section-title" style="font-size: 1rem;">Popular Websites for Testing</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            example_cols = st.columns(3)
            
            with example_cols[0]:
                st.markdown("""
                <div class="section-container" style="margin: 0.5rem 0;">
                    <div style="display: flex; align-items: center; gap: 0.5rem; margin-bottom: 1rem;">
                        <div class="section-icon" style="background: #dc2626; width: 2rem; height: 2rem;">NEWS</div>
                        <h4 style="color: #dc2626; margin: 0;">News & Media</h4>
                    </div>
                    <div style="display: flex; flex-direction: column; gap: 0.5rem;">
                        <a href="https://www.bbc.com/news" target="_blank" class="action-button outline" style="padding: 0.5rem; font-size: 0.8rem;">BBC News</a>
                        <a href="https://www.cnn.com" target="_blank" class="action-button outline" style="padding: 0.5rem; font-size: 0.8rem;">CNN</a>
                        <a href="https://www.reuters.com" target="_blank" class="action-button outline" style="padding: 0.5rem; font-size: 0.8rem;">Reuters</a>
                        <a href="https://www.npr.org" target="_blank" class="action-button outline" style="padding: 0.5rem; font-size: 0.8rem;">NPR</a>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            
            with example_cols[1]:
                st.markdown("""
                <div class="section-container" style="margin: 0.5rem 0;">
                    <div style="display: flex; align-items: center; gap: 0.5rem; margin-bottom: 1rem;">
                        <div class="section-icon" style="background: #2563eb; width: 2rem; height: 2rem;">TECH</div>
                        <h4 style="color: #2563eb; margin: 0;">Technology</h4>
                    </div>
                    <div style="display: flex; flex-direction: column; gap: 0.5rem;">
                        <a href="https://techcrunch.com" target="_blank" class="action-button outline" style="padding: 0.5rem; font-size: 0.8rem;">TechCrunch</a>
                        <a href="https://www.wired.com" target="_blank" class="action-button outline" style="padding: 0.5rem; font-size: 0.8rem;">Wired</a>
                        <a href="https://arstechnica.com" target="_blank" class="action-button outline" style="padding: 0.5rem; font-size: 0.8rem;">Ars Technica</a>
                        <a href="https://www.theverge.com" target="_blank" class="action-button outline" style="padding: 0.5rem; font-size: 0.8rem;">The Verge</a>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            
            with example_cols[2]:
                st.markdown("""
                <div class="section-container" style="margin: 0.5rem 0;">
                    <div style="display: flex; align-items: center; gap: 0.5rem; margin-bottom: 1rem;">
                        <div class="section-icon" style="background: #16a34a; width: 2rem; height: 2rem;">MED</div>
                        <h4 style="color: #16a34a; margin: 0;">Health & Wellness</h4>
                    </div>
                    <div style="display: flex; flex-direction: column; gap: 0.5rem;">
                        <a href="https://www.healthline.com" target="_blank" class="action-button outline" style="padding: 0.5rem; font-size: 0.8rem;">Healthline</a>
                        <a href="https://www.webmd.com" target="_blank" class="action-button outline" style="padding: 0.5rem; font-size: 0.8rem;">WebMD</a>
                        <a href="https://www.aarp.org/health/" target="_blank" class="action-button outline" style="padding: 0.5rem; font-size: 0.8rem;">AARP Health</a>
                        <a href="https://www.mayoclinic.org" target="_blank" class="action-button outline" style="padding: 0.5rem; font-size: 0.8rem;">Mayo Clinic</a>
                    </div>
                </div>
                """, unsafe_allow_html=True)
        
        return
    
    # Analysis section
    st.markdown("""
    <div class="section-container">
        <div class="section-header">
            <div class="section-icon" style="background: linear-gradient(135deg, #6366f1, #8b5cf6);">
                CFG
            </div>
            <div>
                <div class="section-title">Analysis Configuration</div>
                <div class="section-description">Review your settings before starting the analysis</div>
            </div>
        </div>
    """, unsafe_allow_html=True)
    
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
    sidebar_button_clicked = st.button("Start Analysis", type="primary", use_container_width=True)
    
    st.markdown("</div>", unsafe_allow_html=True)
    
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
            status_text.text("Step 1/4: Collecting article URLs...")
            progress_bar.progress(0.25)
            
            with st.spinner("Analyzing website..."):
                results = system.analyze_website(config['max_articles'])
            
            progress_bar.progress(1.0)
            status_text.text("Analysis complete!")
            
            # Store results and API keys in session state
            st.session_state.analysis_results = results
            st.session_state.analysis_complete = True
            st.session_state.api_keys = api_keys  # Store for clustering analysis
            
            # Success message
            st.success(f"Successfully analyzed {results.total_articles} articles!")
            
        except Exception as e:
            st.error(f"Analysis failed: {str(e)}")
            st.exception(e)
            return
    
    # Display results if analysis is complete
    if st.session_state.analysis_complete and st.session_state.analysis_results:
        st.markdown("---")
        display_analysis_results(st.session_state.analysis_results)
    
    # Footer
    st.markdown("""
    <div class="platform-footer">
        <div style="display: flex; align-items: center; justify-content: center; gap: 1rem; margin-bottom: 1rem;">
            <div class="section-icon" style="background: linear-gradient(135deg, #10b981, #059669);">
                AI
            </div>
            <h3 style="margin: 0; color: white;">AI Theme Extraction Platform</h3>
        </div>
        <p style="margin-bottom: 0.5rem;">Built with Streamlit • Powered by Advanced AI</p>
        <p style="margin: 0;">For technical support, check the <a href="https://github.com/your-repo">documentation</a></p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main() 
