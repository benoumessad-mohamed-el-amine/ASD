import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.preprocessing import StandardScaler

df = pd.DataFrame({
    'PatientID': ['P001', 'P002', 'P003', 'P004', 'P005', 'P006', 'P007', 'P008', 'P009', 'P010', 'P003', 'P007'],
    'Age': [25, np.nan, 65, 50, 80, 120, 45, 38, np.nan, 55, 65, 45],
    'BloodPressure': [120, 130, np.nan, 110, 200, 95, 125, 118, 122, 210, np.nan, 125],
    'Cholesterol': [200, 180, 250, 190, 300, 180, np.nan, 210, 220, 350, 250, np.nan],
    'Gender': ['Female', 'male', 'Male', 'female', 'MALE', None, 'Female', 'female', 'FEMALE', 'Male', 'Male', 'Female'],
    'Diagnosis': ['Diabetes', 'Healthy', 'Diabetes', 'Healthy', 'Hypertension', 'Healthy', 'Diabetes', 'Healthy', None, 'Hypertension', 'Diabetes', 'Diabetes']
})

print("=== Part 1: Inspection and Cleaning ===")
print(df.head())
print(df.tail())
print(df.shape)
df.info()
print(df.isnull().sum())
print(df.describe())
print(df.describe(include='object'))

print("Duplicates:", df.duplicated().sum())
df = df.drop_duplicates().reset_index(drop=True)
print("Shape after removing duplicates:", df.shape)

print(df['Gender'].unique())
print(df['Diagnosis'].unique())
df['Gender'] = df['Gender'].str.strip().str.capitalize()
df['Diagnosis'] = df['Diagnosis'].str.strip().str.capitalize()
print(df['Gender'].unique())

num_cols = df.select_dtypes(include='number').columns
cat_cols = df.select_dtypes(include='object').columns.drop('PatientID')
print("Numerical:", list(num_cols))
print("Categorical:", list(cat_cols))

for col in num_cols:
    df[col] = df[col].fillna(df[col].median())
for col in cat_cols:
    df[col] = df[col].fillna(df[col].mode()[0])
print(df.isnull().sum())
print(df)

print("\n=== Part 2: Outliers ===")
fig, axes = plt.subplots(2, 3, figsize=(14, 8))
for i, col in enumerate(num_cols):
    axes[0, i].hist(df[col], bins=8, edgecolor='black')
    axes[0, i].set_title(col)
    axes[1, i].boxplot(df[col])
    axes[1, i].set_title(col)
plt.tight_layout()
plt.show()

for col in num_cols:
    z = (df[col] - df[col].mean()) / df[col].std()
    q1 = df[col].quantile(0.25)
    q3 = df[col].quantile(0.75)
    iqr = q3 - q1
    iqr_out = df[(df[col] < q1 - 1.5 * iqr) | (df[col] > q3 + 1.5 * iqr)]
    print(col)
    print("  Z-score (|z| > 3):", df.loc[z.abs() > 3, 'PatientID'].tolist())
    print("  Z-score (|z| > 2):", df.loc[z.abs() > 2, 'PatientID'].tolist())
    print("  IQR:", iqr_out['PatientID'].tolist())

print("""
Comparison: with only 10 rows, Z-score |z| > 3 finds nothing (the outliers inflate the std).
With |z| > 2 it finds P006 (Age) and P010 (Cholesterol). IQR finds the same ones plus
BloodPressure for P005, P006 and P010, so IQR is more sensitive on small data.
Decision:
- Age 120 (P006) is impossible -> replaced by the median age.
- BloodPressure 95/200/210 and Cholesterol 350 are possible real values
  (the high ones belong to Hypertension patients) -> kept.
""")
df.loc[df['Age'] > 100, 'Age'] = df.loc[df['Age'] <= 100, 'Age'].median()
print(df)

df.to_csv('tutorial5/medical_cleaned.csv', index=False)

print("\n=== Part 3: Feature Transformation ===")
df_ml = df.copy()
df_ml['Gender'] = df_ml['Gender'].map({'Female': 0, 'Male': 1})
df_ml = pd.get_dummies(df_ml, columns=['Diagnosis'], dtype=int)

scaler = StandardScaler()
df_ml[num_cols] = scaler.fit_transform(df_ml[num_cols])
print(df_ml)
print(df_ml[num_cols].mean().round(2))
print(df_ml[num_cols].std(ddof=0).round(2))

df_ml.to_csv('tutorial5/medical_preprocessed.csv', index=False)

print("\n=== Part 4: Visualization ===")
clean = pd.read_csv('tutorial5/medical_cleaned.csv')

sns.scatterplot(data=clean, x='Age', y='BloodPressure', hue='Gender', s=100)
plt.title('Age vs Blood Pressure')
plt.show()

sns.boxplot(data=clean, x='Diagnosis', y='Cholesterol')
plt.title('Cholesterol by Diagnosis')
plt.show()

pivot = clean.pivot_table(values='BloodPressure', index='Diagnosis', columns='Gender', aggfunc='mean')
print(pivot)
sns.heatmap(pivot, annot=True, fmt='.1f', cmap='Reds')
plt.title('Average Blood Pressure by Diagnosis and Gender')
plt.show()
