import pandas as pd 
import numpy as np
import matplotlib.pyplot as plt 
import seaborn as sns
from factor_analyzer.factor_analyzer import calculate_kmo, calculate_bartlett_sphericity
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA

# Citire date si scurta verificare
date=pd.read_csv("data/processed/body_performance_clean.csv")
print("Dimensiune: ",date.shape)
print("Valori lipsa: ",date.isnull().sum())

#Selectare coloane numerice ptr PCA
coloane_numerice=["age", "height_cm", "weight_kg", "body fat_%", "diastolic", "systolic", "gripForce",
    "sit and bend forward_cm", "sit-ups counts", "broad jump_cm"
]
x=date[coloane_numerice].dropna()

#Standardizarea datelor
scaler= StandardScaler()
date_standardizate=scaler.fit_transform(x)

#Matricea de coerelatie, desenata ca heatmap de Maria (outputs/figures/correlation_heatmap.png)
matr_corelatie=x.corr()
print("Matricea de corelatie: \n",matr_corelatie.round(2))

# KMO verifica daca exista suficiente corelatii comune intre variabile.
# Calculam atat valoarea globala, cat si valorile individuale.
kmo_individual, kmo_global = calculate_kmo(date_standardizate)

print("\nValoare KMO globala:", round(kmo_global, 3))

df_kmo = pd.DataFrame({
    "Variabila": coloane_numerice,
    "KMO individual": kmo_individual.round(3)
})

print("\nValori KMO individuale:\n", df_kmo)
df_kmo.to_csv("outputs/tables/pca_kmo.csv", index=False)

# Bartlett verifica daca matricea de corelatie este diferita semnificativ statistic de matricea identitate.
bartlett_chi2, bartlett_p = calculate_bartlett_sphericity(date_standardizate)

print("\nTestul Bartlett:")
print("Chi-patrat:", round(bartlett_chi2, 3))
print("p-value:", round(bartlett_p, 3))


# Determinantul matricei de corelatie
# Un determinant foarte apropiat de 0 poate indica multicoliniaritate ridicata.
determinant = np.linalg.det(matr_corelatie)

print("\nDeterminantul matricei de corelatie:", round(determinant, 3))


# Salvam rezultatele testelor intr-un tabel
df_teste = pd.DataFrame({
    "Test": ["KMO global", "Bartlett - Chi-patrat","Bartlett - p-value", "Determinant"],
    "Valoare": [kmo_global, bartlett_chi2, bartlett_p, determinant]
})

df_teste.to_csv("outputs/tables/pca_teste_adecvare.csv", index=False)


#ACP
pca=PCA()
scoruri=pca.fit_transform(date_standardizate)

# Valorile proprii arata varianta explicata de fiecare componenta.
val_proprii=pca.explained_variance_

# Procentul de varianta explicata de fiecare componenta si cumulat.
var_procente=pca.explained_variance_ratio_*100
var_cumulata=var_procente.cumsum()

# Tabel cu varianta explicata de componente
tabel_var=pd.DataFrame({
    "Componenta": ["PC "+str(i+1) for i in range(len(coloane_numerice))],
    "Valoare proprie": val_proprii.round(2),
    "Procentul de varianta": var_procente.round(2),
    "Varianta cumulata": var_cumulata.round(2)
})

print("\nVariabilitatea componentelor:\n",tabel_var.to_string(index=False))
tabel_var.to_csv("outputs/tables/pca_varianta.csv", index=False)


# Alegerea numarului de componente principale

# Criteriul Kaiser: pastram componentele cu valoarea proprie mai mare decat 1.
nr_comp_kaiser=(val_proprii>1).sum()
print("\nNumarul de componente dupa criteriul Kaiser: ",nr_comp_kaiser)

# Criteriul variantei cumulate: alegem numarul minim de componente necesar pentru a explica cel putin 80% din varianta totala.
nr_prag_80=(var_cumulata<80).sum()+1
print("\nNumarul de componente dupa criteriul 80% varianta: ",nr_prag_80)

# Alegem un numar de componente care respecta ambele criterii,
# pastrand minimum doua componente pentru reprezentarea grafica PC1-PC2.
k=max(nr_comp_kaiser, nr_prag_80, 2)

# Scree Plot (Ne ajuta sa obs unde apare cotul curbei si care comp au val proprii > 1.)
plt.plot(range(1, len(coloane_numerice) + 1), val_proprii, marker="o")
plt.axhline(1, linestyle="--", color="red", label="Kaiser (lambda = 1)")
plt.xlabel("Componenta")
plt.ylabel("Valoare proprie")
plt.title("Scree Plot (ACP)")
plt.legend()
plt.savefig("outputs/figures/pca_scree_plot.png", dpi=200)
plt.close()

# Calculul loadings si al comunalitatilor

# Loadings arata legatura dintre variabilele initiale si componentele principale.
# Folosim doar componentele retinute.

loadings=pca.components_[:k].T * np.sqrt(val_proprii[:k])
df_loadings=pd.DataFrame(loadings, index=coloane_numerice, columns=["PC"+str(i+1) for i in range(k)])

# Comunalitatile arata cat din varianta fiecarei variabile este explicata de componentele principale retinute.
comunalitati=(loadings**2).sum(axis=1)
df_loadings["Comunalitati"]=comunalitati

print("\nLoadings si comunalitati:\n",df_loadings.round(2))
df_loadings.round(3).to_csv("outputs/tables/pca_loadings.csv")

#Heatmap pentru loadings
sns.heatmap( df_loadings.iloc[:, :k], annot=True, cmap="coolwarm", center=0)
plt.title("Loadings ACP")
plt.savefig("outputs/figures/pca_loadings_heatmap.png", dpi=200)
plt.close()

# Calculul cos2 si al contributiilor variabilelor

# cos2 arata cat de bine este reprezentata fiecare variabila pe fiecare componenta principala.
# Pentru variabile standardizate, cos2 este egal cu loadings la patrat.
cos2 = loadings ** 2
df_cos2 = pd.DataFrame(cos2,index=coloane_numerice, columns=["PC" + str(i + 1) for i in range(k)])
df_cos2["Cos2 total"] = cos2.sum(axis=1)
df_cos2.round(3).to_csv("outputs/tables/pca_cos2.csv")

# Contributiile arata cat contribuie fiecare variabila la formarea unei componente principale.
contributii = (loadings ** 2) / val_proprii[:k] * 100
df_contributii = pd.DataFrame(contributii, index=coloane_numerice,columns=["PC" + str(i + 1) for i in range(k)])

print("\nContributiile variabilelor (%):\n")
print(df_contributii.round(2))

df_contributii.round(3).to_csv("outputs/tables/pca_contributii.csv")

# Salvam scorurile componentelor retinute si informatiile despre fiecare persoana.
df_scoruri=pd.DataFrame(scoruri[:,:k], columns=["PC"+str(i+1) for i in range(k)])
df_scoruri["class"]=date.loc[x.index, "class"].values
df_scoruri["gender"] = date.loc[x.index, "gender"].values
df_scoruri.to_csv("outputs/tables/pca_scores.csv", index=False)


#Scatter plot pentru PC1 si PC2, colorat dupa clasa
df_plot=pd.DataFrame({
    "PC1": scoruri[:,0],
    "PC2": scoruri[:,1],
    "class": date["class"]
})

sns.scatterplot(data=df_plot, x="PC1", y="PC2", hue="class", alpha=0.5, s=15)
plt.title("Scoruri ACP (PC1 vs PC2)")
plt.savefig("outputs/figures/pca_scatter_plot.png", dpi=200)
plt.close()


# Scatter plot pentru PC1 si PC2, colorat dupa gen
sns.scatterplot(data=df_scoruri,x="PC1",y="PC2",hue="gender",alpha=0.5,s=15)
plt.title("Scoruri ACP (PC1 si PC2) - colorare dupa gen")
plt.tight_layout()
plt.savefig("outputs/figures/pca_scatter_gender.png", dpi=200)
plt.close()


# cos2=(loadings**2).div(comunalitati, axis=0).fillna(0)
# df_cos2=pd.DataFrame(cos2, index=coloane_numerice, columns=["PC"+str(i+1) for i in range(k)])
# df_cos2.round(3).to_csv("outputs/tables/pca_cos2.csv")

