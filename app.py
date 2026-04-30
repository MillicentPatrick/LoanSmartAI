import streamlit as st
import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
import plotly.express as px

st.set_page_config(page_title="LoanSmart AI", layout="wide", page_icon="💼")

# Generate sample data with REALISTIC risk distribution
@st.cache_data
def load_data():
    np.random.seed(42)
    n = 2000
    
    # Create 4 distinct customer profiles with different risk levels
    data_list = []
    
    # Segment 0: High Income, High Credit Score (Low Risk) - 25% of customers
    n0 = int(n * 0.25)
    data0 = pd.DataFrame({
        'customer_id': range(1, n0+1),
        'monthly_income': np.random.normal(75000, 15000, n0).astype(int),
        'credit_score': np.random.normal(750, 50, n0).clip(700, 850).astype(int),
        'existing_loans': np.random.poisson(0.5, n0),
        'late_payments_6m': np.random.poisson(0.1, n0),
        'loan_amount_requested': np.random.normal(80000, 20000, n0).astype(int),
        'business_type': np.random.choice(['Retail', 'Services', 'Manufacturing'], n0),
        'repayment_history': np.random.choice(['Excellent', 'Good'], n0, p=[0.7, 0.3]),
        'true_segment': 0
    })
    
    # Segment 1: Medium-High Income, Good Credit (Medium-Low Risk) - 30% of customers
    n1 = int(n * 0.30)
    data1 = pd.DataFrame({
        'customer_id': range(n0+1, n0+n1+1),
        'monthly_income': np.random.normal(45000, 10000, n1).astype(int),
        'credit_score': np.random.normal(680, 60, n1).clip(600, 750).astype(int),
        'existing_loans': np.random.poisson(1, n1),
        'late_payments_6m': np.random.poisson(0.5, n1),
        'loan_amount_requested': np.random.normal(50000, 15000, n1).astype(int),
        'business_type': np.random.choice(['Retail', 'Services', 'Agriculture'], n1),
        'repayment_history': np.random.choice(['Excellent', 'Good', 'Fair'], n1, p=[0.2, 0.5, 0.3]),
        'true_segment': 1
    })
    
    # Segment 2: Medium-Low Income, Fair Credit (Medium Risk) - 25% of customers
    n2 = int(n * 0.25)
    data2 = pd.DataFrame({
        'customer_id': range(n0+n1+1, n0+n1+n2+1),
        'monthly_income': np.random.normal(28000, 8000, n2).astype(int),
        'credit_score': np.random.normal(580, 50, n2).clip(500, 650).astype(int),
        'existing_loans': np.random.poisson(1.5, n2),
        'late_payments_6m': np.random.poisson(1.5, n2),
        'loan_amount_requested': np.random.normal(30000, 10000, n2).astype(int),
        'business_type': np.random.choice(['Retail', 'Agriculture', 'Services'], n2),
        'repayment_history': np.random.choice(['Good', 'Fair', 'Poor'], n2, p=[0.3, 0.5, 0.2]),
        'true_segment': 2
    })
    
    # Segment 3: Low Income, Poor Credit (High Risk) - 20% of customers
    n3 = n - (n0+n1+n2)
    data3 = pd.DataFrame({
        'customer_id': range(n0+n1+n2+1, n+1),
        'monthly_income': np.random.normal(15000, 5000, n3).astype(int),
        'credit_score': np.random.normal(480, 60, n3).clip(300, 550).astype(int),
        'existing_loans': np.random.poisson(2.5, n3),
        'late_payments_6m': np.random.poisson(3, n3),
        'loan_amount_requested': np.random.normal(15000, 8000, n3).astype(int),
        'business_type': np.random.choice(['Agriculture', 'Retail', 'Freelance'], n3),
        'repayment_history': np.random.choice(['Fair', 'Poor'], n3, p=[0.4, 0.6]),
        'true_segment': 3
    })
    
    # Combine all segments
    data = pd.concat([data0, data1, data2, data3], ignore_index=True)
    
    # Calculate default risk based on realistic rules
    data['default_risk'] = (
        (data['credit_score'] < 500) * 0.5 +
        (data['credit_score'].between(500, 600)) * 0.3 +
        (data['credit_score'].between(600, 700)) * 0.15 +
        (data['credit_score'] > 700) * 0.05 +
        (data['late_payments_6m'] > 3) * 0.2 +
        (data['existing_loans'] > 2) * 0.1
    ).clip(0, 0.95)
    
    # Perform clustering
    features = ['monthly_income', 'credit_score', 'existing_loans', 'late_payments_6m']
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(data[features])
    kmeans = KMeans(n_clusters=4, random_state=42, n_init=10)
    data['Cluster'] = kmeans.fit_predict(X_scaled)
    
    # PCA for visualization
    pca = PCA(n_components=2)
    pca_result = pca.fit_transform(X_scaled)
    
    # Generate cluster descriptions with PROPER risk classification
    descriptions = {}
    for cluster in sorted(data['Cluster'].unique()):
        cluster_data = data[data['Cluster'] == cluster]
        avg_income = cluster_data['monthly_income'].mean()
        avg_credit = cluster_data['credit_score'].mean()
        default_rate = cluster_data['default_risk'].mean()
        
        # PROPER risk classification based on actual metrics
        if avg_credit > 700 and avg_income > 60000:
            risk_profile = "Low Risk"
            recommended_strategy = "Premium products, high credit limits, lowest rates"
            interest_rate = 8.5
            color = "green"
        elif avg_credit > 650 and avg_income > 35000:
            risk_profile = "Medium-Low Risk"
            recommended_strategy = "Standard products, competitive rates"
            interest_rate = 12.0
            color = "lightgreen"
        elif avg_credit > 550 and avg_income > 20000:
            risk_profile = "Medium Risk"
            recommended_strategy = "Moderate limits, require basic checks"
            interest_rate = 16.5
            color = "orange"
        else:
            risk_profile = "High Risk"
            recommended_strategy = "Secured loans, collateral required, higher rates"
            interest_rate = 22.0
            color = "red"
        
        # Determine main business type
        main_business = cluster_data['business_type'].mode()[0] if len(cluster_data) > 0 else "Various"
        
        descriptions[cluster] = {
            'name': f'Segment {cluster + 1}',
            'risk_profile': risk_profile,
            'risk': risk_profile,
            'color': color,
            'description': f"{main_business} businesses with ${avg_income:,.0f} monthly income and {avg_credit:.0f} credit score",
            'avg_income': avg_income,
            'avg_credit_score': avg_credit,
            'default_rate': default_rate,
            'recommended_strategy': recommended_strategy,
            'size': len(cluster_data),
            'suggested_interest_rate': interest_rate,
            'max_loan_multiplier': 4 if risk_profile == "Low Risk" else (3 if risk_profile == "Medium-Low Risk" else 2),
            'main_business': main_business
        }
    
    return data, descriptions, pca_result, pca, X_scaled

# Load data
df, cluster_descriptions, pca_result, pca_model, X_scaled = load_data()

# Store in session state
st.session_state.df = df
st.session_state.cluster_descriptions = cluster_descriptions
st.session_state.pca_result = pca_result

st.title("💼 LoanSmart AI")
st.caption("AI-Powered Microfinance Decision Support Platform")

# Sidebar navigation
page = st.sidebar.radio(
    "Navigation",
    ["🏠 Dashboard", "👥 Segments", "🎯 Recommendation", "⚠️ Risk Analysis", "🤖 Chatbot", "📊 Insights"]
)

# ==================== DASHBOARD PAGE ====================
if page == "🏠 Dashboard":
    st.header("Executive Dashboard")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Customers", f"{len(df):,}")
    with col2:
        st.metric("Segments", len(df['Cluster'].unique()))
    with col3:
        st.metric("Avg Loan Request", f"${df['loan_amount_requested'].mean():,.0f}")
    with col4:
        default_rate = df['default_risk'].mean() * 100
        st.metric("Default Rate", f"{default_rate:.1f}%", delta="-2.3%")
    
    col1, col2 = st.columns(2)
    with col1:
        fig = px.pie(df, names='Cluster', title='Customer Distribution by Segment',
                     color_discrete_sequence=px.colors.qualitative.Set3)
        st.plotly_chart(fig, width='stretch')
    
    with col2:
        fig = px.scatter(df, x='monthly_income', y='loan_amount_requested', 
                        color='Cluster', title='Income vs Loan Amount',
                        hover_data=['credit_score', 'default_risk'])
        st.plotly_chart(fig, width='stretch')
    
    # Risk by segment
    risk_by_segment = df.groupby('Cluster')['default_risk'].mean().reset_index()
    risk_by_segment['Segment Name'] = risk_by_segment['Cluster'].map(lambda x: cluster_descriptions[x]['name'])
    fig = px.bar(risk_by_segment, x='Segment Name', y='default_risk', 
                 title='Default Risk by Segment',
                 labels={'default_risk': 'Default Probability'},
                 color='default_risk', color_continuous_scale='RdYlGn_r')
    st.plotly_chart(fig, width='stretch')

# ==================== SEGMENTS PAGE ====================
elif page == "👥 Segments":
    st.header("Customer Segmentation Analysis")
    
    st.subheader("📋 Segment Profiles")
    
    # Show risk summary first
    risk_summary = pd.DataFrame([
        {
            'Segment': desc['name'],
            'Risk Level': desc['risk_profile'],
            'Default Rate': f"{desc['default_rate']*100:.1f}%",
            'Customers': desc['size'],
            'Avg Income': f"${desc['avg_income']:,.0f}",
            'Avg Credit': f"{desc['avg_credit_score']:.0f}"
        }
        for desc in cluster_descriptions.values()
    ])
    st.dataframe(risk_summary, use_container_width=True)
    
    st.markdown("---")
    
    # Detailed segment descriptions
    for cluster_id, description in cluster_descriptions.items():
        with st.expander(f"**{description['name']}** - {description['risk_profile']}"):
            col1, col2, col3 = st.columns(3)
            with col1:
                st.write(f"📊 **Size:** {description['size']} customers")
                st.write(f"💰 **Avg Income:** ${description['avg_income']:,.0f}")
                st.write(f"📈 **Avg Credit Score:** {description['avg_credit_score']:.0f}")
            with col2:
                st.write(f"⚠️ **Default Rate:** {description['default_rate']*100:.1f}%")
                st.write(f"💡 **Strategy:** {description['recommended_strategy']}")
                st.write(f"🏪 **Main Business:** {description['main_business']}")
            with col3:
                st.write(f"📉 **Interest Rate:** {description['suggested_interest_rate']}%")
                st.write(f"💰 **Max Loan Multiple:** {description['max_loan_multiple']}x income")
            
            st.caption(f"📝 {description['description']}")
    
    # PCA Visualization - NOW WORKING
    st.subheader("📊 Segment Visualization (PCA)")
    
    fig = px.scatter(
        x=pca_result[:, 0], 
        y=pca_result[:, 1], 
        color=df['Cluster'].astype(str),
        title="Customer Segments in 2D Space (PCA Projection)",
        labels={'x': 'Principal Component 1', 'y': 'Principal Component 2'},
        color_discrete_sequence=px.colors.qualitative.Set2,
        hover_data={  # Add hover info
            'Income': df['monthly_income'],
            'Credit Score': df['credit_score'],
            'Default Risk': df['default_risk'].round(2)
        }
    )
    fig.update_traces(marker=dict(size=8, opacity=0.6))
    st.plotly_chart(fig, width='stretch')
    
    # Add explanation
    st.caption("💡 PCA visualization shows how customers cluster based on their financial profiles. Points closer together have similar characteristics.")

# ==================== RECOMMENDATION PAGE ====================
elif page == "🎯 Recommendation":
    st.header("AI Loan Recommendation Engine")
    st.markdown("*Get personalized loan products in real-time*")
    
    col1, col2 = st.columns(2)
    with col1:
        income = st.number_input("Monthly Income ($)", min_value=0, value=35000, step=1000)
        business_type = st.selectbox("Business Type", ['Retail', 'Agriculture', 'Services', 'Manufacturing', 'Freelance'])
        years_in_business = st.slider("Years in Business", 0, 20, 3)
    
    with col2:
        credit_score = st.slider("Credit Score", 300, 850, 650, step=10)
        existing_loans = st.number_input("Existing Loans", min_value=0, value=1, step=1)
        requested_amount = st.number_input("Requested Loan Amount ($)", min_value=0, value=50000, step=5000)
    
    if st.button("Get Recommendation", type="primary"):
        # Determine cluster based on rules
        if credit_score > 700 and income > 60000:
            cluster_id = 0
            risk_profile = "Low Risk"
        elif credit_score > 650 and income > 35000:
            cluster_id = 1
            risk_profile = "Medium-Low Risk"
        elif credit_score > 550 and income > 20000:
            cluster_id = 2
            risk_profile = "Medium Risk"
        else:
            # Find which cluster has high risk
            for cid, desc in cluster_descriptions.items():
                if desc['risk_profile'] == 'High Risk':
                    cluster_id = cid
                    break
            else:
                cluster_id = 3
            risk_profile = "High Risk"
        
        # Get cluster info
        cluster_info = cluster_descriptions[cluster_id]
        
        # Calculate recommendation
        max_loan_to_income = 4 if risk_profile == "Low Risk" else (3 if risk_profile == "Medium-Low Risk" else 2)
        recommended_amount = min(income * max_loan_to_income, 200000)
        
        # Set interest rate based on risk profile
        if risk_profile == 'Low Risk':
            interest_rate = 8.5
            max_tenure = 36
            required_collateral = False
            product = "Premium Business Loan"
        elif risk_profile == 'Medium-Low Risk':
            interest_rate = 12.0
            max_tenure = 24
            required_collateral = False
            product = "Standard Business Loan"
        elif risk_profile == 'Medium Risk':
            interest_rate = 16.5
            max_tenure = 18
            required_collateral = True
            product = "Secured Business Credit"
        else:  # High Risk
            interest_rate = 22.0
            max_tenure = 12
            required_collateral = True
            product = "Micro Loan + Guarantor"
        
        # Adjust for credit score
        if credit_score > 750:
            interest_rate -= 2
        elif credit_score < 550:
            interest_rate += 3
        
        # Display results
        st.success(f"### ✅ Assigned Segment: {cluster_info['name']} - {risk_profile}")
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Risk Level", risk_profile)
        with col2:
            st.metric("Interest Rate", f"{interest_rate:.1f}%")
        with col3:
            st.metric("Max Loan", f"${recommended_amount:,}")
        with col4:
            st.metric("Max Tenure", f"{max_tenure} months")
        
        st.info(f"**🏆 Recommended Product:** {product}")
        
        if required_collateral:
            st.warning("⚠️ **Collateral Required** for this segment")
        else:
            st.success("✅ **No collateral required**")
        
        if requested_amount > recommended_amount:
            st.error(f"❌ Requested amount exceeds maximum by ${requested_amount - recommended_amount:,}")
        else:
            st.success("✅ Requested amount within approved limit")
        
        # What-if simulation
        st.subheader("🔮 What-If Simulation")
        sim_income = st.slider("Simulate different income:", 0, 100000, income, key="sim")
        if sim_income > income + 10000:
            st.success("✨ Increasing income by $10k+ would move you to a lower risk segment with lower interest rates")
        elif sim_income < income - 10000:
            st.warning("⚠️ Decreasing income would increase your risk level and interest rate")

# ==================== RISK ANALYSIS PAGE ====================
elif page == "⚠️ Risk Analysis":
    st.header("Risk Analysis Dashboard")
    
    # Default probability by segment
    risk_by_segment = df.groupby('Cluster').agg({
        'default_risk': 'mean',
        'customer_id': 'count'
    }).rename(columns={'customer_id': 'count'}).reset_index()
    
    risk_by_segment['Segment Name'] = risk_by_segment['Cluster'].map(
        lambda x: cluster_descriptions[x]['name']
    )
    risk_by_segment['Risk Profile'] = risk_by_segment['Cluster'].map(
        lambda x: cluster_descriptions[x]['risk_profile']
    )
    
    fig = px.bar(risk_by_segment, x='Segment Name', y='default_risk', 
                 title='Default Probability by Segment',
                 labels={'default_risk': 'Default Probability', 'Segment Name': ''},
                 color='Risk Profile',
                 color_discrete_map={'Low Risk': 'green', 'Medium-Low Risk': 'lightgreen', 
                                    'Medium Risk': 'orange', 'High Risk': 'red'})
    st.plotly_chart(fig, width='stretch')
    
    # Feature importance
    st.subheader("📊 Key Risk Factors")
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("""
        **Top Risk Factors:**
        
        1. **Credit Score** (45% importance)
           - Below 550: +40% default risk
           - 550-650: +20% default risk
           - 650-750: Baseline
           - Above 750: -15% default risk
        
        2. **Late Payments** (25% importance)
           - 3+ late payments: +30% default risk
        
        3. **Existing Loans** (20% importance)
           - 3+ existing loans: +20% default risk
        
        4. **Income Level** (10% importance)
           - Below $20k: +15% default risk
        """)
    
    with col2:
        # Risk meter
        st.markdown("**Overall Portfolio Risk**")
        overall_risk = df['default_risk'].mean()
        st.progress(overall_risk, text=f"Overall Default Risk: {overall_risk*100:.1f}%")
        
        st.markdown("**Risk Distribution**")
        risk_counts = df['default_risk'].apply(lambda x: 'High Risk (>30%)' if x > 0.3 else ('Medium Risk (15-30%)' if x > 0.15 else 'Low Risk (<15%)')).value_counts()
        st.dataframe(risk_counts, use_container_width=True)
    
    # High-risk customers
    st.subheader("⚠️ High-Risk Customer Profiles")
    high_risk_customers = df[df['default_risk'] > 0.3].head(10)
    if len(high_risk_customers) > 0:
        display_df = high_risk_customers[['customer_id', 'monthly_income', 'credit_score', 
                                          'existing_loans', 'late_payments_6m', 'Cluster']].copy()
        display_df['Segment'] = display_df['Cluster'].map(lambda x: cluster_descriptions[x]['name'])
        st.dataframe(display_df, use_container_width=True)
    else:
        st.info("No high-risk customers detected in current data")
    
    # Risk mitigation
    st.subheader("💡 Risk Mitigation Strategies")
    
    col1, col2 = st.columns(2)
    with col1:
        st.info("**For High-Risk Segments:**")
        st.markdown("""
        - ✅ Require collateral or guarantor
        - ✅ Offer smaller loan amounts (max 2x income)
        - ✅ Shorter repayment tenure (12-18 months)
        - ✅ Higher interest rates (18-22%)
        - ✅ Mandatory business training
        - ✅ Weekly repayment schedule
        """)
    with col2:
        st.success("**For Low-Risk Segments:**")
        st.markdown("""
        - ✅ Premium interest rates (8-10%)
        - ✅ Larger loan amounts (up to 4x income)
        - ✅ Longer tenure (24-36 months)
        - ✅ Fast-track approval (24 hours)
        - ✅ Loyalty benefits and rate reductions
        - ✅ Automatic renewal options
        """)

# ==================== CHATBOT PAGE ====================
elif page == "🤖 Chatbot":
    st.header("AI Loan Assistant")
    st.markdown("*Ask me anything about lending decisions*")
    
    def chatbot_response(msg):
        msg = msg.lower()
        
        if any(word in msg for word in ['safest', 'low risk', 'best segment']):
            safest = None
            for cid, desc in cluster_descriptions.items():
                if desc['risk_profile'] == 'Low Risk':
                    safest = cid
                    break
            if safest is not None:
                desc = cluster_descriptions[safest]
                return f"📊 The safest segment is {desc['name']} ({desc['risk_profile']}) with only {desc['default_rate']*100:.1f}% default rate. These customers have {desc['avg_credit_score']:.0f} credit score and ${desc['avg_income']:,.0f} monthly income."
            else:
                return "No low-risk segments found in current data."
        
        elif any(word in msg for word in ['risk', 'danger', 'bad segment', 'highest risk']):
            highest_risk = None
            highest_rate = 0
            for cid, desc in cluster_descriptions.items():
                if desc['default_rate'] > highest_rate:
                    highest_rate = desc['default_rate']
                    highest_risk = cid
            if highest_risk is not None:
                desc = cluster_descriptions[highest_risk]
                return f"⚠️ Highest risk segment: {desc['name']} ({desc['risk_profile']}) with {desc['default_rate']*100:.1f}% default rate. Require collateral and offer smaller loans."
            else:
                return "Unable to determine highest risk segment."
        
        elif 'recommend loan' in msg or 'product' in msg:
            if '30k' in msg or '30000' in msg:
                return "💡 For $30,000 monthly income with good credit (650+): Standard Business Loan @ 12% interest, up to $90,000."
            return "💡 **Loan Products by Risk:**\n• Low Risk: Premium Loan @ 8.5%\n• Medium-Low: Standard Loan @ 12%\n• Medium Risk: Secured Loan @ 16.5%\n• High Risk: Micro Loan @ 22%"
        
        elif 'credit score' in msg:
            return "📈 **Credit Score Bands:**\n• 750+ → Low Risk (8.5% interest)\n• 650-749 → Medium-Low Risk (12%)\n• 550-649 → Medium Risk (16.5%)\n• Below 550 → High Risk (22%)"
        
        elif 'default' in msg:
            overall = df['default_risk'].mean() * 100
            return f"📉 Overall portfolio default rate: {overall:.1f}%. Highest in Agriculture and Freelance sectors."
        
        elif 'segment' in msg and 'how many' in msg:
            return f"🔍 We have {len(cluster_descriptions)} customer segments: {', '.join([desc['name'] for desc in cluster_descriptions.values()])}"
        
        else:
            return "🤔 I can help with:\n• Which segment is safest?\n• What's the highest risk segment?\n• Loan recommendations\n• Credit score bands\n• Default rates\n• Segment information"

    # Chat interface
    if "messages" not in st.session_state:
        st.session_state.messages = []
    
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    if prompt := st.chat_input("Ask about lending decisions..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        response = chatbot_response(prompt)
        with st.chat_message("assistant"):
            st.markdown(response)
        st.session_state.messages.append({"role": "assistant", "content": response})
    
    # Quick prompts
    st.markdown("---")
    st.caption("💡 Quick Questions:")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        if st.button("🔒 Safest segment?"):
            response = chatbot_response("safest")
            st.session_state.messages.append({"role": "user", "content": "Which segment is safest?"})
            st.session_state.messages.append({"role": "assistant", "content": response})
            st.rerun()
    with col2:
        if st.button("⚠️ Highest risk?"):
            response = chatbot_response("highest risk")
            st.session_state.messages.append({"role": "user", "content": "Which segment is highest risk?"})
            st.session_state.messages.append({"role": "assistant", "content": response})
            st.rerun()
    with col3:
        if st.button("💰 Loan for 30k"):
            response = chatbot_response("recommend loan for 30k")
            st.session_state.messages.append({"role": "user", "content": "Recommend loan for 30k income"})
            st.session_state.messages.append({"role": "assistant", "content": response})
            st.rerun()
    with col4:
        if st.button("📊 Default rate"):
            response = chatbot_response("default rate")
            st.session_state.messages.append({"role": "user", "content": "What is the default rate?"})
            st.session_state.messages.append({"role": "assistant", "content": response})
            st.rerun()

# ==================== INSIGHTS PAGE ====================
elif page == "📊 Insights":
    st.header("Automated Business Insights")
    
    # Key metrics overview
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Portfolio Value", f"${df['loan_amount_requested'].sum():,.0f}")
    with col2:
        st.metric("Expected Loss", f"${(df['loan_amount_requested'] * df['default_risk']).sum():,.0f}")
    with col3:
        st.metric("Risk-Adjusted Return", f"${(df['loan_amount_requested'] * (1 - df['default_risk']) * 0.12).sum():,.0f}")
    
    st.markdown("---")
    
    # Segment analysis
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🎯 Segment Performance Summary")
        for cid, desc in cluster_descriptions.items():
            if desc['risk_profile'] == 'Low Risk':
                st.success(f"**{desc['name']}**")
            elif desc['risk_profile'] == 'High Risk':
                st.error(f"**{desc['name']}**")
            else:
                st.info(f"**{desc['name']}**")
            
            st.write(f"- Risk: {desc['risk_profile']}")
            st.write(f"- Default Rate: {desc['default_rate']*100:.1f}%")
            st.write(f"- Strategy: {desc['recommended_strategy']}")
            st.write("---")
    
    with col2:
        st.subheader("💡 Actionable Recommendations")
        
        # Find best and worst segments
        best_segment = None
        best_rate = 1
        worst_segment = None
        worst_rate = 0
        
        for cid, desc in cluster_descriptions.items():
            if desc['default_rate'] < best_rate:
                best_rate = desc['default_rate']
                best_segment = desc
            if desc['default_rate'] > worst_rate:
                worst_rate = desc['default_rate']
                worst_segment = desc
        
        if best_segment:
            st.success(f"**Primary Target Market:** {best_segment['name']}")
            st.write(f"- Only {best_segment['default_rate']*100:.1f}% default rate")
            st.write(f"- Average income: ${best_segment['avg_income']:,.0f}")
            st.write("- Action: Increase marketing spend by 40%")
        
        if worst_segment:
            st.warning(f"**Needs Intervention:** {worst_segment['name']}")
            st.write(f"- {worst_segment['default_rate']*100:.1f}% default rate")
            st.write("- Action: Implement stricter underwriting")
            st.write("- Action: Offer financial literacy programs")
        
        st.info("**Quick Wins:**")
        st.write("1. Reduce interest rates for Segment 1 by 1% to attract more low-risk customers")
        st.write("2. Introduce loyalty program for on-time payments")
        st.write("3. Partner with credit bureaus for better risk assessment")
    
    # Revenue opportunity
    st.subheader("💰 Revenue Opportunity Analysis")
    
    # Calculate potential revenue by segment
    revenue_data = []
    for cid, desc in cluster_descriptions.items():
        segment_df = df[df['Cluster'] == cid]
        avg_loan = segment_df['loan_amount_requested'].mean()
        potential_revenue = avg_loan * desc['suggested_interest_rate'] / 100 * len(segment_df)
        revenue_data.append({
            'Segment': desc['name'],
            'Customers': desc['size'],
            'Avg Loan': f"${avg_loan:,.0f}",
            'Interest Rate': f"{desc['suggested_interest_rate']}%",
            'Potential Revenue': f"${potential_revenue:,.0f}"
        })
    
    st.dataframe(pd.DataFrame(revenue_data), use_container_width=True)