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