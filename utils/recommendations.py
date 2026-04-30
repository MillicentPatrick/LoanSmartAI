import numpy as np

def recommend_loan(customer_data, cluster_descriptions, cluster_id):
    """Business rules-based loan recommendation"""
    
    monthly_income = customer_data['monthly_income']
    credit_score = customer_data['credit_score']
    cluster_info = cluster_descriptions[cluster_id]
    
    # Business rules layer (real-world constraints)
    max_loan_to_income = 3  # 3x monthly income max
    recommended_amount = min(monthly_income * max_loan_to_income, 200000)
    
    # Interest rate based on risk profile
    if cluster_info['risk_profile'] == 'Low Risk':
        interest_rate = 8.5
        max_tenure = 36
        required_collateral = False
    elif cluster_info['risk_profile'] == 'Medium-Low Risk':
        interest_rate = 12.0
        max_tenure = 24
        required_collateral = False
    elif cluster_info['risk_profile'] == 'Medium Risk':
        interest_rate = 16.5
        max_tenure = 18
        required_collateral = True
    else:  # High Risk
        interest_rate = 22.0
        max_tenure = 12
        required_collateral = True
    
    # Adjust based on credit score
    if credit_score > 750:
        interest_rate -= 2
    elif credit_score < 550:
        interest_rate += 3
    
    products = {
        'Low Risk': 'Premium Business Loan',
        'Medium-Low Risk': 'Standard Business Loan',
        'Medium Risk': 'Secured Business Credit',
        'High Risk': 'Micro Loan + Guarantor Required'
    }
    
    return {
        'recommended_product': products[cluster_info['risk_profile']],
        'max_loan_amount': int(recommended_amount),
        'suggested_interest_rate': round(interest_rate, 1),
        'max_tenure_months': max_tenure,
        'collateral_required': required_collateral,
        'risk_level': cluster_info['risk_profile'],
        'segment': cluster_info['name']
    }