import streamlit as st
import pandas as pd
import random

st.header("🤖 LoanSmart AI Assistant")
st.markdown("*Ask me anything about lending decisions*")

# Check if we have the required data from session state
if 'df' not in st.session_state or 'cluster_descriptions' not in st.session_state:
    st.error("⚠️ Please load the main app first. Data not found in session.")
    st.stop()

# Get data from session state
df = st.session_state.df
cluster_descriptions = st.session_state.cluster_descriptions

# Simple rule-based chatbot (no API key needed)
def get_bot_response(user_input):
    user_input = user_input.lower()
    
    # Business knowledge base
    if any(word in user_input for word in ['safest', 'low risk', 'best segment']):
        safest = df.groupby('Cluster')['default_risk'].mean().idxmin()
        return f"📊 The safest segment is {cluster_descriptions[safest]['name']} with only {cluster_descriptions[safest]['default_rate']*100:.1f}% default rate. Focus marketing here."
    
    elif any(word in user_input for word in ['risk', 'danger', 'bad segment']):
        riskiest = df.groupby('Cluster')['default_risk'].mean().idxmax()
        return f"⚠️ Highest risk segment: {cluster_descriptions[riskiest]['name']}. Require collateral and offer smaller loans."
    
    elif 'recommend loan' in user_input or 'product' in user_input:
        return "💡 For low-risk borrowers: Premium Business Loan @ 8.5%. For high-risk: Micro Loan + Guarantor @ 22% interest."
    
    elif 'credit score' in user_input:
        return "📈 Credit score bands: 750+ (Excellent/Low Risk), 650-749 (Good), 550-649 (Fair), Below 550 (High Risk)"
    
    elif 'default' in user_input:
        return f"📉 Overall default rate: {df['default_risk'].mean()*100:.1f}%. Highest in Agriculture sector."
    
    elif 'segment' in user_input and 'how many' in user_input:
        n_segments = len(cluster_descriptions)
        return f"🔍 We have {n_segments} customer segments. Segment 1 is our lowest risk, Segment {n_segments} is highest risk."
    
    else:
        return "🤔 I can help with: segment safety, risk analysis, loan products, credit scores, or default rates. Try asking!"

# Chat interface
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
if prompt := st.chat_input("Ask about lending decisions..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    
    response = get_bot_response(prompt)
    with st.chat_message("assistant"):
        st.markdown(response)
    st.session_state.messages.append({"role": "assistant", "content": response})

# Quick prompts
st.markdown("---")
st.caption("💡 Try asking: *Which segment is safest?* or *Recommend loan for 30k income*")