import streamlit as st
import plotly.express as px
import pandas as pd

st.header("⚠️ Risk Analysis Dashboard")

# Get data from session state
if 'df' not in st.session_state or 'cluster_descriptions' not in st.session_state:
    st.error("⚠️ Data not loaded. Please run the main app first.")
    st.stop()

df = st.session_state.df
cluster_descriptions = st.session_state.cluster_descriptions

# High-risk customer detection
st.subheader("🔴 High-Risk Customer Segments")

# Default probability by segment
risk_by_segment = df.groupby('Cluster').agg({
    'default_risk': 'mean',
    'customer_id': 'count'
}).rename(columns={'customer_id': 'count'}).reset_index()

# Add segment names
risk_by_segment['Segment Name'] = risk_by_segment['Cluster'].map(
    lambda x: cluster_descriptions[x]['name']
)
risk_by_segment['Risk Level'] = risk_by_segment['default_risk'].map(
    lambda x: 'High Risk' if x > 0.3 else ('Medium Risk' if x > 0.15 else 'Low Risk')
)

fig = px.bar(risk_by_segment, x='Segment Name', y='default_risk', 
             title='Default Probability by Segment',
             labels={'default_risk': 'Default Probability', 'Segment Name': ''},
             color='Risk Level',
             color_discrete_map={'Low Risk': 'green', 'Medium Risk': 'orange', 'High Risk': 'red'})
st.plotly_chart(fig, use_container_width=True)

# Feature importance explanation
st.subheader("📊 Key Risk Factors")
st.markdown("""
Based on our analysis, the most important factors affecting default risk are:

1. **Credit Score** (40% importance) - Lower scores = higher risk
2. **Late Payments** (25% importance) - History of late payments
3. **Existing Loans** (20% importance) - Multiple loans increase risk
4. **Income Level** (15% importance) - Lower income = higher risk
""")

# High-risk customers table
st.subheader("⚠️ High-Risk Customer Profiles")
high_risk_customers = df[df['default_risk'] == 1].head(10)
if len(high_risk_customers) > 0:
    st.dataframe(
        high_risk_customers[['customer_id', 'monthly_income', 'credit_score', 
                            'existing_loans', 'late_payments_6m', 'Cluster']],
        use_container_width=True
    )
else:
    st.info("No high-risk customers detected in current data")

# Risk mitigation recommendations
st.subheader("💡 Risk Mitigation Strategies")

col1, col2 = st.columns(2)

with col1:
    st.info("**For High-Risk Segments:**")
    st.markdown("""
    - Require collateral or guarantor
    - Offer smaller loan amounts
    - Shorter repayment tenure (12-18 months)
    - Higher interest rates (18-22%)
    - Mandatory business training
    """)

with col2:
    st.success("**For Low-Risk Segments:**")
    st.markdown("""
    - Premium interest rates (8-10%)
    - Larger loan amounts
    - Longer tenure (24-36 months)
    - Fast-track approval
    - Loyalty benefits
    """)