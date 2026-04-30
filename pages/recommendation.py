import streamlit as st
import pandas as pd
import numpy as np

st.header("🎯 AI Loan Recommendation Engine")
st.markdown("*Get personalized loan products in real-time*")

# Get data from session state
if 'df' not in st.session_state or 'cluster_descriptions' not in st.session_state:
    st.error("⚠️ Data not loaded. Please run the main app first.")
    st.stop()

df = st.session_state.df
cluster_descriptions = st.session_state.cluster_descriptions

# Import recommendation function
from utils.recommendations import recommend_loan

# User input form
with st.form("loan_form"):
    col1, col2 = st.columns(2)
    
    with col1:
        income = st.number_input("Monthly Income ($)", min_value=0, value=35000, step=1000)
        business_type = st.selectbox("Business Type", ['Retail', 'Agriculture', 'Services', 'Manufacturing', 'Freelance'])
        years_in_business = st.slider("Years in Business", 0, 20, 3)
    
    with col2:
        credit_score = st.slider("Credit Score", 300, 850, 650, step=10)
        existing_loans = st.number_input("Existing Loans", min_value=0, value=1, step=1)
        requested_amount = st.number_input("Requested Loan Amount ($)", min_value=0, value=50000, step=5000)
    
    submitted = st.form_submit_button("Get Recommendation", type="primary")

if submitted:
    # Create customer profile
    customer = pd.DataFrame({
        'monthly_income': [income],
        'credit_score': [credit_score],
        'existing_loans': [existing_loans],
        'late_payments_6m': [0],
        'business_type': [business_type],
        'repayment_history': ['Good']
    })
    
    # Simple cluster assignment logic
    if credit_score > 700 and income > 50000:
        cluster_id = 0
    elif credit_score > 600 and income > 25000:
        cluster_id = 1
    elif credit_score > 500:
        cluster_id = 2
    else:
        cluster_id = 3
    
    # Get recommendation
    recommendation = recommend_loan(customer.iloc[0], cluster_descriptions, cluster_id)
    
    # Display results
    st.success(f"### ✅ Assigned Segment: {recommendation['segment']}")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Risk Level", recommendation['risk_level'])
    with col2:
        st.metric("Interest Rate", f"{recommendation['suggested_interest_rate']}%")
    with col3:
        st.metric("Max Loan", f"${recommendation['max_loan_amount']:,}")
    with col4:
        st.metric("Max Tenure", f"{recommendation['max_tenure_months']} months")
    
    st.info(f"**🏆 Recommended Product:** {recommendation['recommended_product']}")
    
    if recommendation['collateral_required']:
        st.warning("⚠️ **Collateral Required** for this segment")
    else:
        st.success("✅ **No collateral required**")
    
    # Check if requested amount is within limit
    if requested_amount > recommendation['max_loan_amount']:
        st.error(f"❌ Requested amount exceeds maximum loan amount by ${requested_amount - recommendation['max_loan_amount']:,}")
    else:
        st.success("✅ Requested amount within approved limit")
    
    # Scenario simulation
    st.subheader("🔮 What-If Simulation")
    sim_income = st.slider("Simulate different income:", 0, 100000, income, key="sim_income")
    if sim_income > income + 10000:
        st.success("✨ Increasing income by $10k+ would move you to a lower risk segment with 2-3% lower interest")
    elif sim_income < income - 10000:
        st.warning("⚠️ Decreasing income would increase your risk level and interest rate")