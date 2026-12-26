import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.preprocessing import StandardScaler
from scipy import stats

# incarc setul de date
df=pd.read_csv('../data/raw/bodyPerformance.csv')
print(f'Dimensiunea initiala a setului de date este: {df.shape[0]} randuri x {df.shape[1]} coloane')
print(df.head())

# verificare existenta valori NaN și numărare rânduri identice
print('\nValori lipsa de pe fiecare coloana:\n', df.isnull().sum())
nr_dup=df.duplicated().sum()
# print(nr_dup)
print(f'\nDuplicate gasite: {nr_dup}')
df_clean = df.drop_duplicates().copy()
# .copy() ca sa pastrez originalul df neatins

# curatarea erorilor fiziologice
mask_bp_invalid = (df_clean['diastolic'] <= 0) | (df_clean['systolic'] <= 0) | (df_clean['diastolic'] >= df_clean['systolic'])
mask_zero_invalid = (df_clean['gripForce'] == 0) | (df_clean['broad jump_cm'] == 0)
mask_flex_extreme = (df_clean['sit and bend forward_cm'] > 100) | (df_clean['sit and bend forward_cm'] < -40)

print(f"Erori tensiune arteriala (<=0 sau diastolic>=systolic): {mask_bp_invalid.sum()}")
print(f"Valori 0 imposibile (gripForce / broad jump): {mask_zero_invalid.sum()}")
print(f"Erori extreme flexibilitate (>100 sau <-40 cm): {mask_flex_extreme.sum()}")

df_clean = df_clean[~(mask_bp_invalid | mask_zero_invalid | mask_flex_extreme)].copy()
print(f'\nDimensiuni dupa curatare: {df_clean.shape[0]} randuri (eliminate: {df.shape[0] - df_clean.shape[0]})')

# pastrez doar col numerice
num_cols=[
    'age', 'height_cm','weight_kg','body fat_%','diastolic','systolic','gripForce'
    ,'sit and bend forward_cm','sit-ups counts','broad jump_cm'
]
# std-standard deviation sau cat se imprastie valorile in jurul mediei
# skewness sau asimetria, imi arata in ce parte este deformata distributia datelor
# kurtosis sau aplatizare, imi arata cum e vf distributiei (lepto, mezo, plati)
# statistica descriptiva, salvare .csv
desc=df_clean[num_cols].describe().T
desc['median']=df_clean[num_cols].median()
desc['skewness']=df_clean[num_cols].skew()
desc['kurtosis']=df_clean[num_cols].kurtosis()
desc=desc[['count', 'mean', 'median', 'std','min','25%','50%','75%','max','skewness', 'kurtosis']]
desc.round(3).to_csv('../outputs/tables/statistica_descriptiva.csv')
print('\nStatistici descriptive salvate in outputs/tables/statistica_descriptiva.csv')

# echilibrul claselor si distributia genului
print('\nDistributie class:\n', df_clean['class'].value_counts())
print('\nDistributia genului: \n', df_clean['gender'].value_counts())

# heatmap corelatii intre var numerice
plt.figure(figsize = (10,10))
corelatii=df_clean[num_cols].corr()
# corr() ia var 2 cate 2 si le compara
sns.heatmap(corelatii, annot=True, fmt='.2f', cmap='coolwarm', center=0)
plt.title('Matricea de corelatie intre variabilele numerice')
plt.tight_layout()
plt.savefig('../outputs/figures/correlation_heatmap.png')
plt.show()

# boxplot
fig, ax=plt.subplots(2, 5, figsize=(20,8))
ax=ax.flatten()
# flatten() face ca forma initiala de tabel al lui ax sa se transforme intr un fel de vector pe care sa l parcurg cu for
for i, col in enumerate(num_cols):
    sns.boxplot(data=df_clean, x="class", y=col, order=["A", "B", "C", "D"], palette="Set2", hue="class", ax=ax[i],
                legend=False)
    ax[i].set_title(col)
    ax[i].set_xlabel("")
    ax[i].set_ylabel("")

plt.suptitle('Distributia variabilelor numerice pe clase (A-D)', fontsize=14)
plt.tight_layout()
plt.savefig('../outputs/figures/correlation_boxplot.png')
plt.show()

# salvare dataset curatat pt pca si lda
df_clean.to_csv("../data/processed/body_performance_clean.csv", index=False)
print("Setul curatat a fost salvat in data/processed/body_performance_clean.csv")


























