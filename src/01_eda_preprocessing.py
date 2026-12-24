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