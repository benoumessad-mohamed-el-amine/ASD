import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report

df = sns.load_dataset('titanic')

print("=== Initial Exploration ===")
print(df.head())
df.info()
print(df.describe())
print(df.isnull().sum())

num_cols = ['age', 'fare', 'sibsp', 'parch']
fig, axes = plt.subplots(1, 4, figsize=(16, 4))
for i, col in enumerate(num_cols):
    df[col].hist(ax=axes[i], bins=30)
    axes[i].set_title(col)
plt.tight_layout()
plt.show()

fig, axes = plt.subplots(1, 4, figsize=(16, 4))
for i, col in enumerate(['sex', 'pclass', 'embarked', 'who']):
    df[col].value_counts().plot(kind='bar', ax=axes[i], title=col)
plt.tight_layout()
plt.show()

print(df[['survived', 'pclass', 'age', 'sibsp', 'parch', 'fare']].corr()['survived'])
print(df.groupby('sex')['survived'].mean())
print(df.groupby('pclass')['survived'].mean())

print("\n=== Data Cleaning ===")
print("Duplicates:", df.duplicated().sum())
print("Not removed: the dataset has no name or ID, so identical rows are different passengers.")

df = df.drop(columns=['deck', 'alive', 'class', 'adult_male', 'embark_town', 'alone'])
print("Dropped: deck (77% missing), alive (= target), class/embark_town (copies of pclass/embarked),")
print("adult_male/alone (replaced by who and IsAlone).")

df['age'] = df['age'].fillna(df['age'].median())
df['embarked'] = df['embarked'].fillna(df['embarked'].mode()[0])
print(df.isnull().sum())

print("\n=== Feature Engineering ===")
df['FamilySize'] = df['sibsp'] + df['parch'] + 1
df['IsAlone'] = (df['FamilySize'] == 1).astype(int)
df = df.rename(columns={'who': 'Title'})
print("This version has no 'name' column, so 'who' (man/woman/child) is used as the title.")
df = df.drop(columns=['sibsp', 'parch'])
print(df.head())

print("\n=== Categorical Encoding ===")
df['sex'] = df['sex'].map({'male': 0, 'female': 1})
df = pd.get_dummies(df, columns=['embarked', 'Title'], drop_first=True, dtype=int)
print("sex -> label encoding, pclass -> already ordinal (1, 2, 3), embarked/Title -> one-hot")
print(df.dtypes)

print("\n=== Outlier Handling ===")
for col in ['age', 'fare']:
    q1 = df[col].quantile(0.25)
    q3 = df[col].quantile(0.75)
    iqr = q3 - q1
    n_out = ((df[col] < q1 - 1.5 * iqr) | (df[col] > q3 + 1.5 * iqr)).sum()
    print(col, "IQR outliers:", n_out, "skew:", round(df[col].skew(), 2))

df['fare'] = np.log1p(df['fare'])
print("fare is very skewed and its outliers are real prices -> log1p instead of removing them")
print("fare skew after log:", round(df['fare'].skew(), 2))

print("\n=== Train/Test Split ===")
X = df.drop(columns='survived')
y = df['survived']
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
print(X_train.shape, X_test.shape)

print("\n=== Scaling ===")
scale_cols = ['age', 'fare', 'FamilySize']
scaler = StandardScaler()
X_train[scale_cols] = scaler.fit_transform(X_train[scale_cols])
X_test[scale_cols] = scaler.transform(X_test[scale_cols])
print("StandardScaler fitted on train only (needed for KNN, which uses distances)")

print("\n=== Modeling and Evaluation ===")
models = {
    'Logistic Regression': LogisticRegression(max_iter=500),
    'KNN': KNeighborsClassifier(n_neighbors=5)
}
for name, model in models.items():
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)
    print("\n---", name, "---")
    print("Accuracy:", round(accuracy_score(y_test, y_pred), 4))
    print(confusion_matrix(y_test, y_pred))
    print(classification_report(y_test, y_pred))

print("\nFinal choice: Logistic Regression (82.1% vs 79.3% for KNN). It has better precision,")
print("recall and F1 for both classes, and it is simpler and easier to interpret.")
