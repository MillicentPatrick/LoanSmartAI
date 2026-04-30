import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

st.header("🏠 Executive Dashboard")

# Get data from session state
if 'df' not in st.session_state:
    st.error("⚠️ Data not loaded. Please run the main app first.")
    st.stop()

df = st.session_state.df

# KPIs
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Total Customers", f"{len(df):,}")
with col2:
    st.metric("Customer Segments", len(df['Cluster'].unique()))
with col3:
    st.metric("Avg Loan Request", f"${df['loan_amount_requested'].mean():,.0f}")
with col4:
    default_rate = df['default_risk'].mean() * 100
    st.metric("Default Rate", f"{default_rate:.1f}%", delta="-2.3%")

# Visualizations
col1, col2 = st.columns(2)

with col1:
    fig = px.pie(df, names='Cluster', title='Customer Distribution by Segment',
                 color_discrete_sequence=px.colors.qualitative.Set3)
    st.plotly_chart(fig, use_container_width=True)

with col2:
    fig = px.scatter(df, x='monthly_income', y='loan_amount_requested', 
                     color='Cluster', title='Income vs Loan Amount',
                     hover_data=['credit_score', 'default_risk'])
    st.plotly_chart(fig, use_container_width=True)

# Risk heatmap
risk_by_segment = df.groupby('Cluster')['default_risk'].mean().reset_index()
fig = px.bar(risk_by_segment, x='Cluster', y='default_risk', 
             title='Default Risk by Segment',
             labels={'default_risk': 'Default Probability'},
             color='default_risk', color_continuous_scale='RdYlGn_r')
st.plotly_chart(fig, use_container_width=True)