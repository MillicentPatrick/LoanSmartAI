import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder

def preprocess_data(df):
    """Prepare features for clustering"""
    df_clean = df.copy()
    
    # Encode categorical variables
    le_business = LabelEncoder()
    le_repayment = LabelEncoder()
    
    df_clean['business_type_encoded'] = le_business.fit_transform(df_clean['business_type'])
    df_clean['repayment_encoded'] = le_repayment.fit_transform(df_clean['repayment_history'])
    
    # Select features for clustering
    features = ['monthly_income', 'credit_score', 'existing_loans', 
                'late_payments_6m', 'business_type_encoded', 'repayment_encoded']
    
    X = df_clean[features]
    
    # Scale features
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    return X_scaled, scaler, features