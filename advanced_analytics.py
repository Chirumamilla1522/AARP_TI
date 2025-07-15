#!/usr/bin/env python3
"""
Advanced Analytics Module for Theme Extraction System

Provides theme clustering, visualizations, and executive summary generation
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.graph_objects as go
import plotly.express as px
from wordcloud import WordCloud
import networkx as nx
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans, DBSCAN
from sklearn.decomposition import LatentDirichletAllocation
from sklearn.manifold import TSNE
from sklearn.metrics.pairwise import cosine_similarity
from collections import Counter, defaultdict
import json
import logging
from typing import List, Dict, Any, Tuple, Optional
from datetime import datetime
import re

logger = logging.getLogger(__name__)

class ThemeClusterer:
    """Clusters themes using various algorithms"""
    
    def __init__(self):
        self.vectorizer = TfidfVectorizer(
            max_features=1000,
            stop_words='english',
            ngram_range=(1, 3),
            min_df=2
        )
    
    def cluster_themes_kmeans(self, themes: List[str], n_clusters: int = 5) -> Dict[str, Any]:
        """Cluster themes using K-means with improved parameters"""
        try:
            # Vectorize themes with better parameters
            theme_vectors = self.vectorizer.fit_transform(themes)
            
            # Determine optimal number of clusters (between 3 and min(10, len(themes)//2))
            optimal_clusters = min(max(3, len(themes) // 4), min(10, len(themes) // 2))
            n_clusters = min(optimal_clusters, len(themes))
            
            # Perform K-means clustering with better parameters
            kmeans = KMeans(
                n_clusters=n_clusters, 
                random_state=42,
                n_init=10,  # Multiple initializations for better results
                max_iter=300  # More iterations for convergence
            )
            cluster_labels = kmeans.fit_predict(theme_vectors)
            
            # Group themes by cluster
            clusters = defaultdict(list)
            for theme, label in zip(themes, cluster_labels):
                clusters[f"Cluster {label + 1}"].append(theme)
            
            # Calculate cluster quality metrics
            cluster_sizes = [len(cluster_themes) for cluster_themes in clusters.values()]
            avg_cluster_size = np.mean(cluster_sizes)
            
            return {
                'method': 'kmeans',
                'n_clusters': len(clusters),
                'clusters': dict(clusters),
                'cluster_labels': cluster_labels.tolist(),
                'cluster_sizes': cluster_sizes,
                'avg_cluster_size': avg_cluster_size,
                'inertia': kmeans.inertia_  # Lower is better
            }
        except Exception as e:
            logger.error(f"K-means clustering failed: {e}")
            return {'method': 'kmeans', 'error': str(e)}
    
    def cluster_themes_lda(self, themes: List[str], n_topics: int = 5) -> Dict[str, Any]:
        """Cluster themes using Latent Dirichlet Allocation"""
        try:
            # Vectorize themes
            theme_vectors = self.vectorizer.fit_transform(themes)
            
            # Perform LDA
            lda = LatentDirichletAllocation(
                n_components=min(n_topics, len(themes)),
                random_state=42,
                max_iter=10
            )
            topic_distributions = lda.fit_transform(theme_vectors)
            
            # Get dominant topic for each theme
            dominant_topics = topic_distributions.argmax(axis=1)
            
            # Group themes by topic
            topics = defaultdict(list)
            for theme, topic_id in zip(themes, dominant_topics):
                topics[f"Topic {topic_id + 1}"].append(theme)
            
            return {
                'method': 'lda',
                'n_topics': len(topics),
                'topics': dict(topics),
                'topic_distributions': topic_distributions.tolist()
            }
        except Exception as e:
            logger.error(f"LDA clustering failed: {e}")
            return {'method': 'lda', 'error': str(e)}

class ThemeVisualizer:
    """Creates visualizations for theme analysis"""
    
    def __init__(self):
        plt.style.use('seaborn-v0_8')
        self.colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd', 
                      '#8c564b', '#e377c2', '#7f7f7f', '#bcbd22', '#17becf']
    
    def create_wordcloud(self, themes: List[str], title: str = "Theme Word Cloud") -> str:
        """Create a word cloud from themes"""
        try:
            # Combine all themes into text
            text = ' '.join(themes)
            
            # Create word cloud
            wordcloud = WordCloud(
                width=800, height=400,
                background_color='white',
                colormap='viridis',
                max_words=100,
                contour_width=3,
                contour_color='steelblue'
            ).generate(text)
            
            # Save to file
            filename = f"wordcloud_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            plt.figure(figsize=(12, 8))
            plt.imshow(wordcloud, interpolation='bilinear')
            plt.axis('off')
            plt.title(title, fontsize=16, pad=20)
            plt.tight_layout()
            plt.savefig(filename, dpi=300, bbox_inches='tight')
            plt.close()
            
            logger.info(f"✅ Word cloud saved to {filename}")
            return filename
        except Exception as e:
            logger.error(f"Word cloud creation failed: {e}")
            return ""
    
    def create_theme_network(self, themes: List[str], title: str = "Theme Network") -> str:
        """Create a network graph of related themes with improved connections"""
        try:
            # Create graph
            G = nx.Graph()
            
            # Add nodes (themes)
            for theme in themes:
                G.add_node(theme)
            
            # Add edges based on semantic similarity (word overlap and TF-IDF)
            for i, theme1 in enumerate(themes):
                words1 = set(theme1.lower().split())
                for j, theme2 in enumerate(themes[i+1:], i+1):
                    words2 = set(theme2.lower().split())
                    overlap = len(words1.intersection(words2))
                    
                    # Calculate similarity score
                    if len(words1) > 0 and len(words2) > 0:
                        jaccard_similarity = overlap / len(words1.union(words2))
                        # Only add edge if similarity is above threshold
                        if jaccard_similarity > 0.1 or overlap >= 2:
                            G.add_edge(theme1, theme2, weight=jaccard_similarity)
            
            # Filter out isolated nodes for cleaner visualization
            isolated_nodes = list(nx.isolates(G))
            G.remove_nodes_from(isolated_nodes)
            
            if len(G.nodes()) == 0:
                logger.warning("No meaningful theme connections found for network visualization")
                return ""
            
            # Create visualization with improved layout
            plt.figure(figsize=(20, 15))
            
            # Use different layout algorithms based on graph size
            if len(G.nodes()) <= 10:
                pos = nx.spring_layout(G, k=5, iterations=100, seed=42)
            else:
                pos = nx.kamada_kawai_layout(G, scale=2)
            
            # Calculate node sizes based on degree
            node_sizes = [G.degree(node) * 500 + 1000 for node in G.nodes()]
            
            # Calculate edge weights for visualization
            edge_weights = [G[u][v]['weight'] * 3 for u, v in G.edges()]
            
            # Draw nodes with different colors based on degree
            node_colors = [G.degree(node) for node in G.nodes()]
            
            # Draw the network
            nx.draw_networkx_nodes(G, pos, 
                                 node_color=node_colors,
                                 node_size=node_sizes,
                                 alpha=0.8,
                                 cmap=plt.cm.viridis)
            
            # Draw edges with varying thickness
            nx.draw_networkx_edges(G, pos, 
                                 width=edge_weights,
                                 alpha=0.4,
                                 edge_color='gray')
            
            # Draw labels with better positioning
            nx.draw_networkx_labels(G, pos, 
                                  font_size=9,
                                  font_weight='bold',
                                  bbox=dict(boxstyle="round,pad=0.3", facecolor="white", alpha=0.7))
            
            plt.title(title, fontsize=18, pad=20)
            plt.axis('off')
            
            # Add legend
            plt.figtext(0.02, 0.02, f"Nodes: {len(G.nodes())}, Edges: {len(G.edges())}", 
                       fontsize=10, style='italic')
            
            filename = f"theme_network_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            plt.savefig(filename, dpi=300, bbox_inches='tight', facecolor='white')
            plt.close()
            
            logger.info(f"✅ Theme network saved to {filename}")
            return filename
        except Exception as e:
            logger.error(f"Theme network creation failed: {e}")
            return ""
    
    def create_theme_distribution(self, theme_counts: List[Tuple[str, int]], title: str = "Theme Distribution") -> str:
        """Create a bar chart of theme frequencies"""
        try:
            themes, counts = zip(*theme_counts[:15])  # Top 15 themes
            
            plt.figure(figsize=(12, 8))
            bars = plt.bar(range(len(themes)), counts, color=self.colors[:len(themes)])
            plt.xlabel('Themes', fontsize=12)
            plt.ylabel('Frequency', fontsize=12)
            plt.title(title, fontsize=16, pad=20)
            plt.xticks(range(len(themes)), themes, rotation=45, ha='right')
            plt.tight_layout()
            
            # Add value labels on bars
            for bar, count in zip(bars, counts):
                plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
                        str(count), ha='center', va='bottom')
            
            filename = f"theme_distribution_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            plt.savefig(filename, dpi=300, bbox_inches='tight')
            plt.close()
            
            logger.info(f"✅ Theme distribution saved to {filename}")
            return filename
        except Exception as e:
            logger.error(f"Theme distribution creation failed: {e}")
            return ""
    
    def create_cluster_visualization(self, clusters: Dict[str, List[str]], title: str = "Theme Clusters") -> str:
        """Create a visualization of theme clusters with improved insights"""
        try:
            # Prepare data for visualization
            cluster_data = []
            for cluster_name, themes in clusters.items():
                for theme in themes:
                    cluster_data.append({
                        'cluster': cluster_name,
                        'theme': theme,
                        'length': len(theme.split()),
                        'cluster_size': len(themes)
                    })
            
            df = pd.DataFrame(cluster_data)
            
            # Create subplots for multiple visualizations
            fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(20, 16))
            
            # 1. Cluster size distribution
            cluster_sizes = df.groupby('cluster')['cluster_size'].first().values
            cluster_names = df.groupby('cluster')['cluster_size'].first().index
            bars1 = ax1.bar(range(len(cluster_names)), cluster_sizes, color=self.colors[:len(cluster_names)])
            ax1.set_xlabel('Clusters', fontsize=12)
            ax1.set_ylabel('Number of Themes', fontsize=12)
            ax1.set_title('Cluster Size Distribution', fontsize=14, pad=20)
            ax1.set_xticks(range(len(cluster_names)))
            ax1.set_xticklabels([f'C{i+1}' for i in range(len(cluster_names))])
            
            # Add value labels on bars
            for bar, size in zip(bars1, cluster_sizes):
                ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
                        str(size), ha='center', va='bottom')
            
            # 2. Theme length distribution by cluster
            for i, (cluster_name, group) in enumerate(df.groupby('cluster')):
                ax2.scatter(range(len(group)), group['length'], 
                           label=f'Cluster {i+1}', 
                           color=self.colors[i % len(self.colors)],
                           alpha=0.7, s=100)
            ax2.set_xlabel('Theme Index', fontsize=12)
            ax2.set_ylabel('Theme Length (words)', fontsize=12)
            ax2.set_title('Theme Length by Cluster', fontsize=14, pad=20)
            ax2.legend()
            ax2.grid(True, alpha=0.3)
            
            # 3. Average theme length per cluster
            avg_lengths = df.groupby('cluster')['length'].mean()
            bars3 = ax3.bar(range(len(avg_lengths)), avg_lengths.values, 
                           color=self.colors[:len(avg_lengths)])
            ax3.set_xlabel('Clusters', fontsize=12)
            ax3.set_ylabel('Average Theme Length', fontsize=12)
            ax3.set_title('Average Theme Length by Cluster', fontsize=14, pad=20)
            ax3.set_xticks(range(len(avg_lengths)))
            ax3.set_xticklabels([f'C{i+1}' for i in range(len(avg_lengths))])
            
            # 4. Cluster composition (word cloud style representation)
            ax4.text(0.1, 0.9, 'Cluster Composition Summary:', fontsize=14, fontweight='bold')
            y_pos = 0.8
            for i, (cluster_name, themes) in enumerate(clusters.items()):
                ax4.text(0.1, y_pos, f'{cluster_name}: {len(themes)} themes', 
                        fontsize=10, fontweight='bold')
                y_pos -= 0.05
                # Show first 3 themes as examples
                for theme in themes[:3]:
                    ax4.text(0.15, y_pos, f'• {theme}', fontsize=8)
                    y_pos -= 0.03
                if len(themes) > 3:
                    ax4.text(0.15, y_pos, f'• ... and {len(themes)-3} more', fontsize=8, style='italic')
                    y_pos -= 0.03
                y_pos -= 0.02
            
            ax4.set_xlim(0, 1)
            ax4.set_ylim(0, 1)
            ax4.axis('off')
            ax4.set_title('Cluster Details', fontsize=14, pad=20)
            
            plt.suptitle(title, fontsize=18, y=0.98)
            plt.tight_layout()
            
            filename = f"theme_clusters_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            plt.savefig(filename, dpi=300, bbox_inches='tight')
            plt.close()
            
            logger.info(f"✅ Theme clusters visualization saved to {filename}")
            return filename
        except Exception as e:
            logger.error(f"Cluster visualization creation failed: {e}")
            return ""

class ExecutiveSummaryGenerator:
    """Generates executive summaries from theme analysis"""
    
    def __init__(self, config):
        self.config = config
    
    def generate_summary(self, analysis_result: Dict[str, Any]) -> str:
        """Generate an executive summary from analysis results"""
        try:
            # Extract key information
            total_articles = analysis_result.get('total_articles', 0)
            total_words = analysis_result.get('summary_stats', {}).get('total_words', 0)
            avg_words = analysis_result.get('summary_stats', {}).get('avg_words_per_article', 0)
            
            top_themes = analysis_result.get('theme_analysis', {}).get('top_themes', [])
            clusters = analysis_result.get('clustering', {})
            
            # Generate summary
            summary = f"""
# Executive Summary: Theme Analysis Report
*Generated on {datetime.now().strftime('%B %d, %Y at %I:%M %p')}*

## Analysis Overview
- **Total Articles Analyzed**: {total_articles:,}
- **Total Content Processed**: {total_words:,} words
- **Average Article Length**: {avg_words:.1f} words per article

## Key Findings

### Top Themes Identified
The analysis revealed {len(top_themes)} primary themes across the content:

"""
            
            # Add top themes
            for i, (theme, count) in enumerate(top_themes[:10], 1):
                percentage = (count / total_articles) * 100
                summary += f"{i}. **{theme}** - appears in {count} articles ({percentage:.1f}%)\n"
            
            # Add clustering insights
            if clusters and 'clusters' in clusters:
                summary += f"\n### Theme Clustering Insights\n"
                summary += f"Themes were grouped into {len(clusters['clusters'])} distinct clusters:\n\n"
                
                # Add cluster quality metrics
                if 'avg_cluster_size' in clusters:
                    summary += f"**Clustering Quality Metrics:**\n"
                    summary += f"- Average cluster size: {clusters['avg_cluster_size']:.1f} themes\n"
                    if 'inertia' in clusters:
                        summary += f"- Clustering quality score: {clusters['inertia']:.2f} (lower is better)\n"
                    summary += f"- Cluster size distribution: {clusters.get('cluster_sizes', [])}\n\n"
                
                for cluster_name, cluster_themes in clusters['clusters'].items():
                    summary += f"**{cluster_name}**: {len(cluster_themes)} themes\n"
                    # Show themes with better formatting
                    theme_list = ', '.join(cluster_themes[:3])
                    summary += f"- {theme_list}{'...' if len(cluster_themes) > 3 else ''}\n\n"
            
            # Add recommendations
            summary += f"""
## Strategic Insights

### Content Strategy Recommendations
1. **Focus on High-Impact Themes**: Prioritize content development around the most frequently occurring themes
2. **Address Coverage Gaps**: Identify areas with limited coverage and develop targeted content
3. **Cross-Theme Integration**: Explore opportunities to connect related themes for comprehensive coverage

### Technical Implementation
- **Analysis Method**: Advanced LLM-based theme extraction with clustering and visualization
- **Data Quality**: {total_articles} articles processed with {len(top_themes)} unique themes identified
- **Scalability**: System designed for universal application across different content domains

## Next Steps
1. Review detailed theme analysis in accompanying reports
2. Validate findings with content stakeholders
3. Implement recommendations for content strategy optimization
4. Consider expanding analysis to additional content sources

---
*This report was generated using advanced AI-powered theme extraction and clustering algorithms.*
"""
            
            return summary.strip()
            
        except Exception as e:
            logger.error(f"Executive summary generation failed: {e}")
            return f"Error generating executive summary: {e}"

class AdvancedAnalytics:
    """Main class for advanced analytics functionality"""
    
    def __init__(self, config):
        self.config = config
        self.clusterer = ThemeClusterer()
        self.visualizer = ThemeVisualizer()
        self.summary_generator = ExecutiveSummaryGenerator(config)
    
    def analyze_themes_advanced(self, articles: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Perform advanced theme analysis"""
        logger.info("🔬 Starting advanced theme analysis...")
        
        # Extract all themes
        all_themes = []
        for article in articles:
            if article.get('themes'):
                all_themes.extend(article['themes'])
        
        if not all_themes:
            logger.warning("⚠️  No themes found for advanced analysis")
            return {}
        
        # Count theme frequencies
        theme_counts = Counter(all_themes).most_common()
        
        # Perform clustering
        logger.info("📊 Performing theme clustering...")
        clustering_results = {
            'kmeans': self.clusterer.cluster_themes_kmeans(all_themes),
            'lda': self.clusterer.cluster_themes_lda(all_themes)
        }
        
        # Create visualizations
        logger.info("🎨 Creating visualizations...")
        visualizations = {
            'wordcloud': self.visualizer.create_wordcloud(all_themes),
            'network': self.visualizer.create_theme_network(all_themes),
            'distribution': self.visualizer.create_theme_distribution(theme_counts),
            'clusters': self.visualizer.create_cluster_visualization(
                clustering_results['kmeans'].get('clusters', {})
            )
        }
        
        # Generate executive summary
        logger.info("📝 Generating executive summary...")
        summary_data = {
            'total_articles': len(articles),
            'summary_stats': {
                'total_words': sum(article.get('word_count', 0) for article in articles),
                'avg_words_per_article': sum(article.get('word_count', 0) for article in articles) / len(articles) if articles else 0
            },
            'theme_analysis': {
                'top_themes': theme_counts
            },
            'clustering': clustering_results['kmeans']
        }
        
        executive_summary = self.summary_generator.generate_summary(summary_data)
        
        # Save executive summary
        summary_filename = f"executive_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        with open(summary_filename, 'w', encoding='utf-8') as f:
            f.write(executive_summary)
        
        logger.info(f"✅ Executive summary saved to {summary_filename}")
        
        return {
            'theme_counts': theme_counts,
            'clustering': clustering_results,
            'visualizations': visualizations,
            'executive_summary': executive_summary,
            'summary_filename': summary_filename
        } 