#!/usr/bin/env python3
"""
Advanced Content Clustering & Knowledge Graph Analysis
Implements sophisticated ML techniques for content analysis:
- Hierarchical clustering for nested themes
- DBSCAN for density-based clustering  
- Spectral clustering for complex relationships
- Dynamic topic modeling over time
- Knowledge graph construction
- Graph neural networks for theme propagation
- Community detection in content networks
- Influence analysis between topics
"""

import numpy as np
import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.cluster import AgglomerativeClustering, DBSCAN, SpectralClustering
from sklearn.manifold import TSNE
from sklearn.decomposition import LatentDirichletAllocation, NMF
from sklearn.feature_extraction.text import TfidfVectorizer, CountVectorizer
from sklearn.metrics import silhouette_score, calinski_harabasz_score
from sklearn.preprocessing import StandardScaler
from scipy.cluster.hierarchy import dendrogram, linkage, fcluster
from scipy.spatial.distance import pdist, squareform
from scipy.sparse import csr_matrix
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import warnings
warnings.filterwarnings('ignore')

import logging
# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)
# Advanced NLP imports
try:
    from sentence_transformers import SentenceTransformer
    from gensim.models import LdaModel, CoherenceModel
    from gensim.corpora import Dictionary
    from gensim.models.phrases import Phrases, Phraser
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False
    logger.debug("⚠️  sentence-transformers not available. Install with: pip install sentence-transformers")

try:
    import torch
    import torch.nn as nn
    import torch.nn.functional as F
    from torch_geometric.nn import GCNConv, GATConv
    from torch_geometric.data import Data
    TORCH_GEOMETRIC_AVAILABLE = True
except ImportError:
    TORCH_GEOMETRIC_AVAILABLE = False
    logger.debug("⚠️  torch-geometric not available. Install with: pip install torch-geometric")

import logging
from typing import List, Dict, Tuple, Optional, Any
from datetime import datetime, timedelta
import json
import pickle
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AdvancedContentClustering:
    """Advanced clustering and knowledge graph analysis for content"""
    
    def __init__(self, config: Dict = None):
        self.config = config or {}
        self.embeddings = None
        self.clustering_results = {}
        self.knowledge_graph = None
        self.topic_models = {}
        # Sentence transformer removed; only TF-IDF will be used
        self.sentence_model = None
    
    def prepare_data(self, articles: List[Dict]) -> pd.DataFrame:
        """Prepare articles data for clustering"""
        logger.info("📊 Preparing data for advanced clustering...")
        
        # Extract relevant data
        data = []
        for article in articles:
            # Combine title and themes for analysis
            themes_text = '; '.join(article.get('themes', [])) if article.get('themes') else ''
            content_text = f"{article.get('title', '')} {themes_text}"
            
            data.append({
                'id': article.get('url', ''),
                'title': article.get('title', ''),
                'themes': themes_text,
                'content': content_text,
                'category': article.get('category', ''),
                'word_count': article.get('word_count', 0),
                'publish_date': article.get('publish_date', ''),
                'url': article.get('url', '')
            })
        
        df = pd.DataFrame(data)
        logger.info(f"✅ Prepared {len(df)} articles for clustering")
        return df
    
    def generate_embeddings(self, texts: List[str]) -> np.ndarray:
        """Generate embeddings for text content (TF-IDF only)"""
        logger.info("🧠 Generating embeddings...")
        # Only use TF-IDF
        vectorizer = TfidfVectorizer(
            max_features=1000,
            stop_words='english',
            ngram_range=(1, 2)
        )
        embeddings = vectorizer.fit_transform(texts).toarray()
        logger.info(f"✅ Generated {embeddings.shape} embeddings using TF-IDF")
        return embeddings
    
    def hierarchical_clustering(self, embeddings: np.ndarray, n_clusters: int = 5) -> Dict:
        """Perform hierarchical clustering for nested themes"""
        logger.info("🌳 Performing hierarchical clustering...")
        
        # Check if we have enough samples for clustering
        if len(embeddings) < 2:
            logger.warning("⚠️  Not enough samples for hierarchical clustering (need at least 2)")
            return {
                'method': 'hierarchical',
                'error': 'Not enough samples for clustering',
                'n_samples': len(embeddings),
                'min_required': 2
            }
        
        # Adjust number of clusters if we have fewer samples
        n_clusters = min(n_clusters, len(embeddings) - 1)
        if n_clusters < 2:
            logger.warning("⚠️  Not enough samples for multiple clusters, using single cluster")
            return {
                'method': 'hierarchical',
                'cluster_labels': np.zeros(len(embeddings), dtype=int),
                'n_clusters': 1,
                'n_samples': len(embeddings)
            }
        
        # Perform hierarchical clustering
        clustering = AgglomerativeClustering(
            n_clusters=n_clusters,
            linkage='ward',
            compute_full_tree=True
        )
        
        cluster_labels = clustering.fit_predict(embeddings)
        
        # Calculate linkage matrix for dendrogram
        linkage_matrix = linkage(embeddings, method='ward')
        
        # Calculate cluster quality metrics
        silhouette_avg = silhouette_score(embeddings, cluster_labels)
        calinski_avg = calinski_harabasz_score(embeddings, cluster_labels)
        
        # Find optimal number of clusters
        max_clusters = min(20, len(embeddings) // 2)
        silhouette_scores = []
        calinski_scores = []
        
        for n in range(2, max_clusters + 1):
            temp_clustering = AgglomerativeClustering(n_clusters=n, linkage='ward')
            temp_labels = temp_clustering.fit_predict(embeddings)
            
            if len(set(temp_labels)) > 1:  # Need at least 2 clusters
                sil_score = silhouette_score(embeddings, temp_labels)
                cal_score = calinski_harabasz_score(embeddings, temp_labels)
                silhouette_scores.append(sil_score)
                calinski_scores.append(cal_score)
            else:
                silhouette_scores.append(0)
                calinski_scores.append(0)
        
        # Check if we have valid scores
        if silhouette_scores:
            optimal_clusters = np.argmax(silhouette_scores) + 2
        else:
            optimal_clusters = n_clusters
        
        results = {
            'method': 'hierarchical',
            'cluster_labels': cluster_labels,
            'linkage_matrix': linkage_matrix,
            'silhouette_score': silhouette_avg,
            'calinski_score': calinski_avg,
            'optimal_clusters': optimal_clusters,
            'silhouette_scores': silhouette_scores,
            'calinski_scores': calinski_scores,
            'n_clusters': n_clusters
        }
        
        logger.info(f"✅ Hierarchical clustering complete. Silhouette: {silhouette_avg:.3f}")
        return results
    
    def dbscan_clustering(self, embeddings: np.ndarray, eps: float = 0.5, min_samples: int = 5) -> Dict:
        """Perform DBSCAN clustering for density-based clustering"""
        logger.info("🔍 Performing DBSCAN clustering...")
        
        # Check if we have enough samples for clustering
        if len(embeddings) < 2:
            logger.warning("⚠️  Not enough samples for DBSCAN clustering (need at least 2)")
            return {
                'method': 'dbscan',
                'error': 'Not enough samples for clustering',
                'n_samples': len(embeddings),
                'min_required': 2
            }
        
        # Adjust min_samples if we have fewer samples
        min_samples = min(min_samples, len(embeddings) - 1)
        
        # Standardize embeddings for DBSCAN
        scaler = StandardScaler()
        embeddings_scaled = scaler.fit_transform(embeddings)
        
        # Perform DBSCAN clustering
        clustering = DBSCAN(eps=eps, min_samples=min_samples)
        cluster_labels = clustering.fit_predict(embeddings_scaled)
        
        # Calculate metrics (only for non-noise points)
        non_noise_mask = cluster_labels != -1
        if np.sum(non_noise_mask) > 1:
            silhouette_avg = silhouette_score(
                embeddings_scaled[non_noise_mask], 
                cluster_labels[non_noise_mask]
            )
            calinski_avg = calinski_harabasz_score(
                embeddings_scaled[non_noise_mask], 
                cluster_labels[non_noise_mask]
            )
        else:
            silhouette_avg = 0
            calinski_avg = 0
        
        # Count clusters (excluding noise)
        n_clusters = len(set(cluster_labels)) - (1 if -1 in cluster_labels else 0)
        n_noise = list(cluster_labels).count(-1)
        
        results = {
            'method': 'dbscan',
            'cluster_labels': cluster_labels,
            'silhouette_score': silhouette_avg,
            'calinski_score': calinski_avg,
            'n_clusters': n_clusters,
            'n_noise': n_noise,
            'eps': eps,
            'min_samples': min_samples
        }
        
        logger.info(f"✅ DBSCAN clustering complete. Clusters: {n_clusters}, Noise: {n_noise}")
        return results
    
    def spectral_clustering(self, embeddings: np.ndarray, n_clusters: int = 5) -> Dict:
        """Perform spectral clustering for complex relationships"""
        logger.info("🌈 Performing spectral clustering...")
        
        # Check if we have enough samples for clustering
        if len(embeddings) < 2:
            logger.warning("⚠️  Not enough samples for spectral clustering (need at least 2)")
            return {
                'method': 'spectral',
                'error': 'Not enough samples for clustering',
                'n_samples': len(embeddings),
                'min_required': 2
            }
        
        # Adjust number of clusters if we have fewer samples
        n_clusters = min(n_clusters, len(embeddings) - 1)
        if n_clusters < 2:
            logger.warning("⚠️  Not enough samples for multiple clusters, using single cluster")
            return {
                'method': 'spectral',
                'cluster_labels': np.zeros(len(embeddings), dtype=int),
                'n_clusters': 1,
                'n_samples': len(embeddings)
            }
        
        # Build similarity matrix
        similarity_matrix = self._build_similarity_matrix(embeddings)
        
        # Perform spectral clustering
        clustering = SpectralClustering(
            n_clusters=n_clusters,
            affinity='precomputed',
            random_state=42
        )
        
        cluster_labels = clustering.fit_predict(similarity_matrix)
        
        # Calculate metrics
        silhouette_avg = silhouette_score(embeddings, cluster_labels)
        calinski_avg = calinski_harabasz_score(embeddings, cluster_labels)
        
        results = {
            'method': 'spectral',
            'cluster_labels': cluster_labels,
            'similarity_matrix': similarity_matrix,
            'silhouette_score': silhouette_avg,
            'calinski_score': calinski_avg,
            'n_clusters': n_clusters
        }
        
        logger.info(f"✅ Spectral clustering complete. Silhouette: {silhouette_avg:.3f}")
        return results
    
    def _build_similarity_matrix(self, embeddings: np.ndarray) -> np.ndarray:
        """Build similarity matrix for spectral clustering"""
        # Calculate pairwise distances
        distances = pdist(embeddings, metric='cosine')
        distance_matrix = squareform(distances)
        
        # Convert to similarity matrix using RBF kernel
        sigma = np.median(distance_matrix)
        similarity_matrix = np.exp(-distance_matrix ** 2 / (2 * sigma ** 2))
        
        return similarity_matrix
    
    def dynamic_topic_modeling(self, articles: List[Dict], time_windows: int = 4) -> Dict:
        """Perform dynamic topic modeling over time"""
        logger.info("⏰ Performing dynamic topic modeling...")
        
        # Prepare text data
        texts = []
        dates = []
        
        for article in articles:
            themes_text = '; '.join(article.get('themes', [])) if article.get('themes') else ''
            content = f"{article.get('title', '')} {themes_text}"
            texts.append(content)
            
            # Parse date
            try:
                date_str = article.get('publish_date', '')
                if date_str:
                    date = pd.to_datetime(date_str)
                    dates.append(date)
                else:
                    dates.append(pd.Timestamp.now())
            except (ValueError, TypeError, pd.errors.ParserError):
                dates.append(pd.Timestamp.now())
        
        # Create time windows
        df = pd.DataFrame({'text': texts, 'date': dates})
        df = df.sort_values('date')
        
        # Split into time windows
        time_periods = pd.cut(df['date'], bins=time_windows, labels=False)
        df['time_period'] = time_periods
        
        topic_evolution = {}
        
        for period in range(time_windows):
            period_texts = df[df['time_period'] == period]['text'].tolist()
            
            if len(period_texts) < 5:  # Need minimum texts for topic modeling
                continue
            
            # Perform LDA for this time period
            vectorizer = CountVectorizer(
                max_features=1000,
                stop_words='english',
                ngram_range=(1, 2)
            )
            
            doc_term_matrix = vectorizer.fit_transform(period_texts)
            feature_names = vectorizer.get_feature_names_out()
            
            # LDA topic modeling
            lda = LatentDirichletAllocation(
                n_components=5,
                random_state=42,
                max_iter=100
            )
            
            lda_output = lda.fit_transform(doc_term_matrix)
            
            # Extract topics
            topics = []
            for topic_idx, topic in enumerate(lda.components_):
                top_words = [feature_names[i] for i in topic.argsort()[-10:]]
                topics.append({
                    'topic_id': topic_idx,
                    'top_words': top_words,
                    'topic_weight': topic.sum()
                })
            
            topic_evolution[f'period_{period}'] = {
                'topics': topics,
                'n_articles': len(period_texts),
                'date_range': f"{df[df['time_period'] == period]['date'].min()} to {df[df['time_period'] == period]['date'].max()}"
            }
        
        results = {
            'method': 'dynamic_topic_modeling',
            'topic_evolution': topic_evolution,
            'time_windows': time_windows
        }
        
        logger.info(f"✅ Dynamic topic modeling complete. Periods: {len(topic_evolution)}")
        return results
    
    def build_knowledge_graph(self, articles: List[Dict]) -> nx.Graph:
        """Build knowledge graph from articles"""
        logger.info("🕸️  Building knowledge graph...")
        
        G = nx.Graph()
        
        # Add nodes for articles
        for article in articles:
            article_id = article.get('url', '')
            G.add_node(article_id, 
                      type='article',
                      title=article.get('title', ''),
                      category=article.get('category', ''),
                      word_count=article.get('word_count', 0))
        
        # Add nodes for themes
        all_themes = set()
        for article in articles:
            themes = article.get('themes', [])
            all_themes.update(themes)
        
        for theme in all_themes:
            G.add_node(theme, type='theme')
        
        # Add edges between articles and themes
        for article in articles:
            article_id = article.get('url', '')
            themes = article.get('themes', [])
            
            for theme in themes:
                G.add_edge(article_id, theme, weight=1.0)
        
        # Add edges between related themes (co-occurrence)
        theme_cooccurrence = {}
        for article in articles:
            themes = article.get('themes', [])
            for i, theme1 in enumerate(themes):
                for theme2 in themes[i+1:]:
                    pair = tuple(sorted([theme1, theme2]))
                    theme_cooccurrence[pair] = theme_cooccurrence.get(pair, 0) + 1
        
        # Add theme-theme edges with weights
        for (theme1, theme2), weight in theme_cooccurrence.items():
            if weight > 1:  # Only add edges with multiple co-occurrences
                G.add_edge(theme1, theme2, weight=weight)
        
        # Calculate graph metrics
        graph_metrics = {
            'nodes': G.number_of_nodes(),
            'edges': G.number_of_edges(),
            'density': nx.density(G),
            'average_clustering': nx.average_clustering(G),
            'average_shortest_path': nx.average_shortest_path_length(G) if nx.is_connected(G) else None
        }
        
        self.knowledge_graph = G
        logger.info(f"✅ Knowledge graph built. Nodes: {graph_metrics['nodes']}, Edges: {graph_metrics['edges']}")
        
        return G
    
    def community_detection(self, G: nx.Graph) -> Dict:
        """Detect communities in the knowledge graph"""
        logger.info("👥 Performing community detection...")
        
        # Louvain community detection
        communities = nx.community.louvain_communities(G, weight='weight')
        
        # Label propagation
        label_communities = list(nx.community.label_propagation_communities(G))
        
        # Girvan-Newman (if graph is not too large)
        if G.number_of_nodes() < 100:
            try:
                gn_communities = list(nx.community.girvan_newman(G))
                gn_result = list(gn_communities[0])  # First level
            except (nx.NetworkXError, nx.NetworkXNotImplemented):
                gn_result = []
        else:
            gn_result = []
        
        # Analyze communities
        community_analysis = {}
        
        for i, community in enumerate(communities):
            community_nodes = list(community)
            article_nodes = [n for n in community_nodes if G.nodes[n].get('type') == 'article']
            theme_nodes = [n for n in community_nodes if G.nodes[n].get('type') == 'theme']
            
            community_analysis[f'community_{i}'] = {
                'size': len(community_nodes),
                'articles': len(article_nodes),
                'themes': len(theme_nodes),
                'theme_list': theme_nodes,
                'density': nx.density(G.subgraph(community_nodes))
            }
        
        results = {
            'louvain_communities': communities,
            'label_communities': label_communities,
            'girvan_newman_communities': gn_result,
            'community_analysis': community_analysis,
            'n_communities': len(communities)
        }
        
        logger.info(f"✅ Community detection complete. Communities: {len(communities)}")
        return results
    
    def influence_analysis(self, G: nx.Graph) -> Dict:
        """Analyze influence between topics and articles"""
        logger.info("📊 Performing influence analysis...")
        
        # Centrality measures
        degree_centrality = nx.degree_centrality(G)
        betweenness_centrality = nx.betweenness_centrality(G)
        closeness_centrality = nx.closeness_centrality(G)
        eigenvector_centrality = nx.eigenvector_centrality(G, max_iter=1000)
        
        # PageRank for influence ranking
        pagerank = nx.pagerank(G, weight='weight')
        
        # HITS algorithm for hubs and authorities
        try:
            hubs, authorities = nx.hits(G, max_iter=1000)
        except (nx.NetworkXError, nx.PowerIterationFailedConvergence):
            hubs = {node: 0 for node in G.nodes()}
            authorities = {node: 0 for node in G.nodes()}
        
        # Find most influential themes
        theme_nodes = [n for n in G.nodes() if G.nodes[n].get('type') == 'theme']
        theme_influence = {}
        
        for theme in theme_nodes:
            theme_influence[theme] = {
                'degree_centrality': degree_centrality[theme],
                'betweenness_centrality': betweenness_centrality[theme],
                'closeness_centrality': closeness_centrality[theme],
                'eigenvector_centrality': eigenvector_centrality[theme],
                'pagerank': pagerank[theme],
                'hub_score': hubs[theme],
                'authority_score': authorities[theme]
            }
        
        # Find bridge topics (high betweenness)
        bridge_topics = sorted(theme_influence.items(), 
                             key=lambda x: x[1]['betweenness_centrality'], 
                             reverse=True)[:10]
        
        # Find popular topics (high degree)
        popular_topics = sorted(theme_influence.items(), 
                              key=lambda x: x[1]['degree_centrality'], 
                              reverse=True)[:10]
        
        results = {
            'theme_influence': theme_influence,
            'bridge_topics': bridge_topics,
            'popular_topics': popular_topics,
            'centrality_measures': {
                'degree': degree_centrality,
                'betweenness': betweenness_centrality,
                'closeness': closeness_centrality,
                'eigenvector': eigenvector_centrality,
                'pagerank': pagerank
            }
        }
        
        logger.info(f"✅ Influence analysis complete. Analyzed {len(theme_nodes)} themes")
        return results
    
    def graph_neural_network_analysis(self, G: nx.Graph) -> Dict:
        """Perform graph neural network analysis for theme propagation (theme subgraph only)"""
        if not TORCH_GEOMETRIC_AVAILABLE:
            logger.warning("⚠️  torch-geometric not available for GNN analysis")
            return {}
        
        logger.info("🧠 Performing graph neural network analysis...")
        
        # Filter to theme subgraph
        theme_nodes = [n for n in G.nodes() if G.nodes[n].get('type') == 'theme']
        if len(theme_nodes) < 2:
            logger.warning("⚠️  Not enough theme nodes for GNN analysis")
            return {}
        theme_subgraph = G.subgraph(theme_nodes)
        
        # Build edge index for theme-theme edges
        edge_index = []
        edge_weights = []
        for u, v, data in theme_subgraph.edges(data=True):
            edge_index.append([theme_nodes.index(u), theme_nodes.index(v)])
            edge_index.append([theme_nodes.index(v), theme_nodes.index(u)])  # Undirected
            weight = data.get('weight', 1.0)
            edge_weights.extend([weight, weight])
        if not edge_index:
            logger.warning("⚠️  No theme-theme edges for GNN analysis")
            return {}
        import torch
        import torch.nn as nn
        import torch.nn.functional as F
        from torch_geometric.nn import GCNConv
        from torch_geometric.data import Data
        edge_index = torch.tensor(edge_index, dtype=torch.long).t()
        edge_weights = torch.tensor(edge_weights, dtype=torch.float)
        # One-hot features for themes
        num_nodes = len(theme_nodes)
        x = torch.eye(num_nodes, dtype=torch.float)
        data = Data(x=x, edge_index=edge_index, edge_attr=edge_weights)
        class ThemeGNN(nn.Module):
            def __init__(self, num_features, hidden_dim=64):
                super(ThemeGNN, self).__init__()
                self.conv1 = GCNConv(num_features, hidden_dim)
                self.conv2 = GCNConv(hidden_dim, hidden_dim)
                self.conv3 = GCNConv(hidden_dim, 1)
            def forward(self, x, edge_index, edge_weights):
                x = F.relu(self.conv1(x, edge_index, edge_weights))
                x = F.dropout(x, p=0.5, training=self.training)
                x = F.relu(self.conv2(x, edge_index, edge_weights))
                x = self.conv3(x, edge_index, edge_weights)
                return x
        model = ThemeGNN(num_nodes)
        optimizer = torch.optim.Adam(model.parameters(), lr=0.01)
        model.train()
        for epoch in range(100):
            optimizer.zero_grad()
            out = model(data.x, data.edge_index, data.edge_attr)
            loss = F.mse_loss(out, torch.randn_like(out))  # Dummy target
            loss.backward()
            optimizer.step()
        model.eval()
        with torch.no_grad():
            embeddings = model(data.x, data.edge_index, data.edge_attr)
        theme_embeddings = {theme_nodes[i]: embeddings[i].item() for i in range(num_nodes)}
        results = {
            'method': 'graph_neural_network',
            'theme_embeddings': theme_embeddings,
            'model_trained': True
        }
        logger.info(f"✅ GNN analysis complete. Trained model for {len(theme_nodes)} themes")
        return results
    
    def run_comprehensive_analysis(self, articles: List[Dict]) -> Dict:
        """Run hierarchical clustering analysis for content organization"""
        logger.info("🚀 Starting hierarchical clustering analysis...")
        
        # Check if we have enough articles for meaningful analysis
        if len(articles) < 2:
            logger.warning("⚠️  Not enough articles for comprehensive analysis (need at least 2)")
            return {
                'clustering': {},
                'metadata': {
                    'n_articles': len(articles),
                    'analysis_timestamp': datetime.now().isoformat(),
                    'error': 'Not enough articles for clustering analysis',
                    'min_required': 2
                }
            }
        
        # Prepare data
        df = self.prepare_data(articles)
        
        # Generate embeddings
        embeddings = self.generate_embeddings(df['content'].tolist())
        self.embeddings = embeddings
        
        # Perform hierarchical clustering only
        clustering_results = {}
        hierarchical_results = self.hierarchical_clustering(embeddings)
        clustering_results['hierarchical'] = hierarchical_results
        
        # Compile results
        comprehensive_results = {
            'clustering': clustering_results,
            'metadata': {
                'n_articles': len(articles),
                'analysis_timestamp': datetime.now().isoformat(),
                'embedding_dimension': embeddings.shape[1]
            }
        }
        
        self.clustering_results = comprehensive_results
        logger.info("✅ Hierarchical clustering analysis complete!")
        
        return comprehensive_results
    
    def create_visualizations(self, results: Dict, output_dir: str = "advanced_analytics") -> Dict:
        """Create comprehensive visualizations for all analysis results (no PCA, t-SNE, or UMAP)."""
        logger.info("🎨 Creating advanced visualizations...")
        Path(output_dir).mkdir(exist_ok=True)
        visualization_files = {}
        
        # Check if clustering was successful
        if 'error' in results.get('metadata', {}):
            logger.warning("⚠️  Skipping visualizations due to clustering error")
            return visualization_files
        
        # 1. Hierarchical Clustering Dendrogram
        if 'hierarchical' in results['clustering']:
            hierarchical_data = results['clustering']['hierarchical']
            
            # Check if hierarchical clustering was successful
            if 'error' in hierarchical_data:
                logger.warning("⚠️  Skipping hierarchical dendrogram due to clustering error")
            elif 'linkage_matrix' in hierarchical_data:
                try:
                    fig, ax = plt.subplots(figsize=(12, 8))
                    dendrogram(hierarchical_data['linkage_matrix'])
                    plt.title('Hierarchical Clustering Dendrogram')
                    plt.xlabel('Sample Index')
                    plt.ylabel('Distance')
                    dendrogram_file = f"{output_dir}/hierarchical_dendrogram.png"
                    plt.savefig(dendrogram_file, dpi=300, bbox_inches='tight')
                    plt.close()
                    visualization_files['hierarchical_dendrogram'] = dendrogram_file
                except Exception as e:
                    logger.error(f"Failed to create dendrogram: {e}")
        

        

        

        

        

        
        logger.info(f"✅ Created {len(visualization_files)} visualizations")
        return visualization_files
    
    def generate_executive_summary(self, results: Dict) -> str:
        """Generate executive summary of hierarchical clustering analysis"""
        logger.info("📝 Generating executive summary...")
        
        summary = []
        summary.append("# Hierarchical Clustering Analysis Executive Summary")
        summary.append(f"**Analysis Date:** {results['metadata']['analysis_timestamp']}")
        summary.append(f"**Articles Analyzed:** {results['metadata']['n_articles']}")
        summary.append("")
        
        # Hierarchical Clustering Summary
        summary.append("## 🎯 Hierarchical Clustering Analysis")
        clustering = results['clustering']
        
        if 'hierarchical' in clustering:
            data = clustering['hierarchical']
            summary.append("**Why Hierarchical Clustering?**")
            summary.append("- **Interpretability**: Dendrogram provides clear visual representation of article relationships")
            summary.append("- **No assumptions**: Works well with text data of any cluster shape")
            summary.append("- **Hierarchical structure**: Shows relationships at multiple levels of granularity")
            summary.append("- **Deterministic**: Always produces consistent results")
            summary.append("- **Noise handling**: Can identify outliers and noise points")
            summary.append("- **Scalability**: Efficient for typical article datasets (10-100 articles)")
            summary.append("")
            
            summary.append("**Clustering Results:**")
            summary.append(f"- **Silhouette Score:** {data['silhouette_score']:.3f}")
            summary.append(f"- **Number of Clusters:** {data['n_clusters']}")
            if 'optimal_clusters' in data:
                summary.append(f"- **Optimal Clusters:** {data['optimal_clusters']}")
            summary.append("")
        
        # Recommendations
        summary.append("## 🎯 Strategic Recommendations")
        
        if 'hierarchical' in clustering:
            data = clustering['hierarchical']
            summary.append(f"1. **Content Organization**: Use {data['optimal_clusters']} main content categories based on hierarchical clustering")
            summary.append("2. **Content Strategy**: Focus on the most distinct clusters for targeted content development")
            summary.append("3. **Audience Segmentation**: Use cluster insights to tailor content for different audience segments")
        
        summary.append("")
        summary.append("---")
        summary.append("*This hierarchical clustering analysis provides clear insights into content organization and thematic relationships.*")
        
        return "\n".join(summary)
    
    def save_results(self, results: Dict, output_dir: str = "advanced_analytics") -> Dict:
        """Save all analysis results to files"""
        logger.info("💾 Saving analysis results...")
        
        Path(output_dir).mkdir(exist_ok=True)
        saved_files = {}
        
        # Save comprehensive results as JSON
        results_file = f"{output_dir}/comprehensive_analysis.json"
        
        # Convert NetworkX graph to serializable format
        serializable_results = results.copy()
        if 'knowledge_graph' in serializable_results:
            G = serializable_results['knowledge_graph']['graph']
            # Convert graph to edge list for serialization
            edges = [(u, v, d) for u, v, d in G.edges(data=True)]
            nodes = [(n, d) for n, d in G.nodes(data=True)]
            
            serializable_results['knowledge_graph']['graph'] = {
                'edges': edges,
                'nodes': nodes
            }
        
        with open(results_file, 'w') as f:
            json.dump(serializable_results, f, indent=2, default=str)
        
        saved_files['comprehensive_results'] = results_file
        

        
        # Save embeddings
        if self.embeddings is not None:
            embeddings_file = f"{output_dir}/embeddings.npy"
            np.save(embeddings_file, self.embeddings)
            saved_files['embeddings'] = embeddings_file
        
        # Generate and save executive summary
        summary = self.generate_executive_summary(results)
        summary_file = f"{output_dir}/executive_summary.md"
        with open(summary_file, 'w') as f:
            f.write(summary)
        saved_files['executive_summary'] = summary_file
        
        # Create visualizations
        viz_files = self.create_visualizations(results, output_dir)
        saved_files.update(viz_files)
        
        logger.info(f"✅ Saved {len(saved_files)} files to {output_dir}")
        return saved_files

def main():
    """Example usage of advanced clustering and knowledge graph analysis"""
    # This would be called from the main theme extraction system
    pass

if __name__ == "__main__":
    main() 
