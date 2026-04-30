import pandas as pd
import numpy as np

np.random.seed(42)
n = 5000

# Generate realistic customer profiles
data = pd.DataFrame({
    'customer_id': range(1, n+1),
    'age': np.random.randint(22, 65, n),
    'monthly_income': np.random.gamma(2, 15000, n).astype(int),
    'business_type': np.random.choice(['Retail', 'Agriculture', 'Services', 'Manufacturing', 'Freelance'], n),
    'years_in_business': np.random.exponential(5, n).astype(int),
    'credit_score': np.random.normal(650, 100, n).clip(300, 850).astype(int),
    'existing_loans': np.random.poisson(1.5, n),
    'late_payments_6m': np.random.poisson(0.8, n),
    'loan_amount_requested': np.random.exponential(50000, n).astype(int),
    'repayment_history': np.random.choice(['Excellent', 'Good', 'Fair', 'Poor'], n, p=[0.2,0.4,0.3,0.1])
})

# Create target: default risk (based on realistic rules)
data['default_risk'] = (
    (data['credit_score'] < 550) * 0.4 +
    (data['late_payments_6m'] > 2) * 0.3 +
    (data['repayment_history'] == 'Poor') * 0.2 +
    (data['existing_loans'] > 3) * 0.1
)
data['default_risk'] = (data['default_risk'] > 0.3).astype(int)  # Binary: 1 = high risk

data.to_csv('data/customer_data.csv', index=False)
print(f"Generated {n} customer records")