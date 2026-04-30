import streamlit as st
import plotly.express as px
import pandas as pd

st.header("👥 Customer Segmentation Analysis")

# Get data from session state
if 'df' not in st.session_state or 'cluster_descriptions' not in st.session_state:
    st.error("⚠️ Data not loaded. Please run the main app first.")
    st.stop()

df = st.session_state.df
cluster_descriptions = st.session_state.cluster_descriptions

# Show cluster descriptions (THIS IS KEY)
st.subheader("📋 Segment Profiles")

for cluster_id, description in cluster_descriptions.items():
    with st.expander(f"**{description['name']}** - {description['risk_profile']}"):
        col1, col2 = st.columns(2)
        with col1:
            st.write(f"📊 **Size:** {description['size']} customers")
            st.write(f"💰 **Avg Income:** ${description['avg_income']:,.0f}")
            st.write(f"📈 **Avg Credit Score:** {description['avg_credit_score']:.0f}")
        with col2:
            st.write(f"⚠️ **Default Rate:** {description['default_rate']*100:.1f}%")
            st.write(f"💡 **Strategy:** {description['recommended_strategy']}")
        st.caption(f"📝 {description['description']}")

# Visualization
st.subheader("📊 Segment Visualization (PCA)")
if 'pca_result' in st.session_state:
    pca_result = st.session_state.pca_result
    fig = px.scatter(x=pca_result[:, 0], y=pca_result[:, 1], 
                     color=df['Cluster'].astype(str),
                     title="Customer Segments in 2D Space",
                     labels={'x': 'PCA Component 1', 'y': 'PCA Component 2'},
                     color_discrete_sequence=px.colors.qualitative.Set2)
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("PCA visualization not available")