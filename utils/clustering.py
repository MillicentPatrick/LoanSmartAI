import numpy as np
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
import joblib

def train_kmeans(X_scaled, n_clusters=4):
    """Train KMeans model"""
    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    clusters = kmeans.fit_predict(X_scaled)
    return kmeans, clusters

def generate_cluster_descriptions(df, clusters):
    """Interpretable cluster profiles - THIS IS KEY"""
    
    df_with_clusters = df.copy()
    df_with_clusters['Cluster'] = clusters
    
    descriptions = {}
    
    for cluster in sorted(df_with_clusters['Cluster'].unique()):
        cluster_data = df_with_clusters[df_with_clusters['Cluster'] == cluster]
        
        avg_income = cluster_data['monthly_income'].mean()
        avg_credit = cluster_data['credit_score'].mean()
        default_rate = cluster_data['default_risk'].mean()
        main_business = cluster_data['business_type'].mode()[0]
        
        # Generate human-readable description
        if avg_income > 50000 and avg_credit > 700:
            risk_profile = "Low Risk"
            loan_strategy = "Premium products, high credit limits"
        elif avg_income < 25000 and avg_credit < 550:
            risk_profile = "High Risk"
            loan_strategy = "Small secured loans, higher interest"
        elif avg_credit > 650:
            risk_profile = "Medium-Low Risk"
            loan_strategy = "Standard products, competitive rates"
        else:
            risk_profile = "Medium Risk"
            loan_strategy = "Moderate limits, require collateral"
        
        descriptions[cluster] = {
            'name': f"Segment {cluster + 1}",
            'risk_profile': risk_profile,
            'description': f"{main_business} entrepreneurs with ${avg_income:,.0f} monthly income and {avg_credit:.0f} credit score",
            'avg_income': avg_income,
            'avg_credit_score': avg_credit,
            'default_rate': default_rate,
            'recommended_strategy': loan_strategy,
            'size': len(cluster_data)
        }
    
    return descriptions