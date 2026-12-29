from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.model_selection import train_test_split, StratifiedKFold
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.metrics import accuracy_score, cohen_kappa_score, confusion_matrix, classification_report

# cai pentru date, tabele si grafice
base_dir = Path(__file__).resolve().parent.parent
data_path = base_dir / "data" / "processed" / "body_performance_clean.csv"
tables_dir = base_dir / "outputs" / "tables" / "lda"
figures_dir = base_dir / "outputs" / "figures" / "lda"

tables_dir.mkdir(parents=True, exist_ok=True)
figures_dir.mkdir(parents=True, exist_ok=True)

# citire date si separare predictori vs clasa
date = pd.read_csv(data_path)
print("Dimensiune:", date.shape)
print(date.head())

coloane_numerice = [
    "age", "height_cm", "weight_kg", "body fat_%", "diastolic", "systolic",
    "gripForce", "sit and bend forward_cm", "sit-ups counts", "broad jump_cm"
]
target_col = "class"
clase = ["A", "B", "C", "D"]

x = date[coloane_numerice]
y = date[target_col]

print("Predictori:", coloane_numerice)
print("Target:", target_col)

# distributia claselor
clase_count = y.value_counts().reindex(clase)
print("\nDistributia claselor:\n", clase_count)
clase_count.to_csv(tables_dir / "lda_clase_count.csv")

# mediile predictorilor pe fiecare clasa
medii_predictori = date.groupby(target_col)[coloane_numerice].mean().reindex(clase)
print("\nMediile predictorilor pe clase:\n", medii_predictori.round(2))
medii_predictori.round(3).to_csv(tables_dir / "lda_medii_predictori_pe_clasa.csv")

# verificare multicoliniaritate (vif)
# valori sub 5 indica faptul ca nu avem multicoliniaritate severa intre predictori
vif_valori = np.diag(np.linalg.inv(x.corr()))
df_vif = pd.DataFrame({
    "Variabila": coloane_numerice,
    "VIF": vif_valori.round(3)
}).sort_values(by="VIF", ascending=False)

print("\nValori VIF:\n", df_vif.to_string(index=False))
df_vif.to_csv(tables_dir / "lda_vif.csv", index=False)

# testul anova (f-test) pentru a vedea care variabile difera semnificativ intre clase
lista_anova = []
for col in coloane_numerice:
    grupuri = [date[date[target_col] == c][col] for c in clase]
    f_stat, p_val = stats.f_oneway(*grupuri)
    lista_anova.append({
        "Variabila": col,
        "F_statistic": round(f_stat, 2),
        "p_value": p_val
    })

df_anova = pd.DataFrame(lista_anova).sort_values(by="F_statistic", ascending=False)
print("\nANOVA univariata pe clase:\n", df_anova.to_string(index=False))
df_anova.to_csv(tables_dir / "lda_anova.csv", index=False)

# impartire train / test stratificata (80% train, 20% test)
x_train, x_test, y_train, y_test = train_test_split(
    x,
    y,
    test_size=0.2,
    stratify=y,
    random_state=42
)

print("\nDimensiune x_train:", x_train.shape)
print("Dimensiune x_test:", x_test.shape)
print("\nClase in train:\n", y_train.value_counts().reindex(clase))
print("\nClase in test:\n", y_test.value_counts().reindex(clase))

# standardizare invatata doar pe train (evitam data leakage)
scaler = StandardScaler()
x_train_std = scaler.fit_transform(x_train)
x_test_std = scaler.transform(x_test)

# antrenare model lda
lda = LinearDiscriminantAnalysis()
lda.fit(x_train_std, y_train)

print("\nClasele modelului LDA:", lda.classes_)
print("Probabilitati a priori (priors_):", lda.priors_.round(4))

# varianta explicata de fiecare functie discriminanta (ld1, ld2, ld3)
var_procente = lda.explained_variance_ratio_ * 100
var_cumulata = var_procente.cumsum()

df_varianta = pd.DataFrame({
    "Functie": ["LD1", "LD2", "LD3"],
    "Procent varianta": var_procente.round(2),
    "Varianta cumulata": var_cumulata.round(2)
})
print("\nVarianta discriminata:\n", df_varianta.to_string(index=False))
df_varianta.to_csv(tables_dir / "lda_varianta.csv", index=False)

# scoruri discriminante pe train (z)
z_train = lda.transform(x_train_std)

df_z = pd.DataFrame({
    "LD1": z_train[:, 0],
    "LD2": z_train[:, 1],
    "LD3": z_train[:, 2],
    "class": y_train.values
})
df_z.to_csv(tables_dir / "lda_scoruri_train.csv", index=False)

# matricea de structura (corelatia dintre fiecare variabila si ld1, ld2, ld3)
df_x_std = pd.DataFrame(x_train_std, columns=coloane_numerice)
df_ld = pd.DataFrame(z_train, columns=["LD1", "LD2", "LD3"])

structura = pd.DataFrame(index=coloane_numerice, columns=["LD1", "LD2", "LD3"], dtype=float)
for col in coloane_numerice:
    for ld in ["LD1", "LD2", "LD3"]:
        structura.loc[col, ld] = df_x_std[col].corr(df_ld[ld])

print("\nMatricea de structura (corelatii cu functiile discriminante):\n", structura.round(3))
structura.round(3).to_csv(tables_dir / "lda_structura.csv")

# heatmap pentru matricea de structura
plt.figure(figsize=(8, 6))
sns.heatmap(structura, annot=True, fmt=".2f", cmap="coolwarm", center=0)
plt.title("Matricea de structura LDA")
plt.tight_layout()
plt.savefig(figures_dir / "lda_structure_matrix.png", dpi=200)
plt.close()

# scatter ld1 vs ld2 + centrele claselor (ca in modelul de la laborator)
centre = df_z.groupby("class")[["LD1", "LD2", "LD3"]].mean().reindex(clase)
print("\nCentrele claselor:\n", centre.round(3))
centre.round(3).to_csv(tables_dir / "lda_centroizi_clase.csv")

plt.figure(figsize=(9, 6))
sns.scatterplot(data=df_z, x="LD1", y="LD2", hue="class", hue_order=clase, alpha=0.4, s=18)

plt.scatter(centre["LD1"], centre["LD2"], marker="X", s=200, color="black", label="Centre")
for clasa in centre.index:
    plt.text(centre.loc[clasa, "LD1"], centre.loc[clasa, "LD2"] + 0.15, str(clasa), fontweight="bold")

plt.title("LDA - LD1 vs LD2")
plt.xlabel(f"LD1 ({var_procente[0]:.1f}%)")
plt.ylabel(f"LD2 ({var_procente[1]:.1f}%)")
plt.legend()
plt.tight_layout()
plt.savefig(figures_dir / "lda_scatter_ld1_ld2.png", dpi=200)
plt.close()

# predictii pe setul de test
y_pred = lda.predict(x_test_std)

predictii_test = pd.DataFrame({
    "Clasa_reala": y_test.values,
    "Clasa_prezisa": y_pred
})
predictii_test.to_csv(tables_dir / "lda_predictii_test.csv", index=False)

# acuratete, cohen's kappa si classification report
acuratete = accuracy_score(y_test, y_pred)
kappa = cohen_kappa_score(y_test, y_pred)

print("\nAccuracy pe test:", round(acuratete, 4))
print("Cohen's Kappa:", round(kappa, 4))

raport = pd.DataFrame(classification_report(y_test, y_pred, labels=clase, output_dict=True)).T.round(4)
print("\nClassification Report:\n", raport)
raport.to_csv(tables_dir / "lda_classification_report.csv")

# matricea de confuzie (valori absolute si procente)
cm = confusion_matrix(y_test, y_pred, labels=clase)
cm_norm = confusion_matrix(y_test, y_pred, labels=clase, normalize="true")

df_cm = pd.DataFrame(cm, index=clase, columns=clase)
df_cm_norm = pd.DataFrame((cm_norm * 100).round(2), index=clase, columns=clase)

print("\nMatricea de confuzie:\n", df_cm)
df_cm.to_csv(tables_dir / "lda_confusion_matrix.csv")
df_cm_norm.to_csv(tables_dir / "lda_confusion_matrix_norm.csv")

# heatmap pentru matricea de confuzie
plt.figure(figsize=(7, 5))
sns.heatmap(df_cm, annot=True, fmt="d", cmap="Blues")
plt.title(f"Matrice de confuzie - LDA (Accuracy = {acuratete:.2%})")
plt.xlabel("Clasa prezisa")
plt.ylabel("Clasa reala")
plt.tight_layout()
plt.savefig(figures_dir / "lda_confusion_matrix.png", dpi=200)
plt.close()

# validare incrucisata (10-fold stratified cross-validation) pentru a verifica stabilitatea modelului
cv = StratifiedKFold(n_splits=10, shuffle=True, random_state=42)
scoruri_cv = []

for train_idx, val_idx in cv.split(x, y):
    sc = StandardScaler()
    x_tr = sc.fit_transform(x.iloc[train_idx])
    x_val = sc.transform(x.iloc[val_idx])

    model = LinearDiscriminantAnalysis()
    model.fit(x_tr, y.iloc[train_idx])
    pred_val = model.predict(x_val)
    scoruri_cv.append(accuracy_score(y.iloc[val_idx], pred_val))

cv_medie = np.mean(scoruri_cv)
cv_sd = np.std(scoruri_cv)
print(f"\n10-Fold CV Accuracy: {cv_medie:.4f} (+/- {cv_sd:.4f})")

df_metrici = pd.DataFrame({
    "Metrica": ["Test Accuracy", "Cohen's Kappa", "10-Fold CV Mean", "10-Fold CV SD"],
    "Valoare": [round(acuratete, 4), round(kappa, 4), round(cv_medie, 4), round(cv_sd, 4)]
})
df_metrici.to_csv(tables_dir / "lda_metrici_globale.csv", index=False)

# distributia predictorilor pe clase (ca in cerinta 11 de la laborator)
fig, ax = plt.subplots(2, 5, figsize=(20, 8))
ax = ax.flatten()
for i, col in enumerate(coloane_numerice):
    sns.histplot(
        data=date,
        x=col,
        hue=target_col,
        hue_order=clase,
        kde=True,
        element="step",
        stat="density",
        common_norm=False,
        ax=ax[i],
        legend=(i == 0)
    )
    ax[i].set_title(col)
    ax[i].set_xlabel("")
    ax[i].set_ylabel("Densitate" if i % 5 == 0 else "")

plt.suptitle("Distributia predictorilor pe clase (A-D)", fontsize=14)
plt.tight_layout()
plt.savefig(figures_dir / "lda_distributii_predictori.png", dpi=200)
plt.close()

# comparatie 1: lda cu variabila gender (codificata 0/1)
x_gen = x.copy()
x_gen["gender"] = (date["gender"] == "M").astype(int)

scaler_g = StandardScaler()
x_train_g = scaler_g.fit_transform(x_gen.loc[x_train.index])
x_test_g = scaler_g.transform(x_gen.loc[x_test.index])

lda_gen = LinearDiscriminantAnalysis()
lda_gen.fit(x_train_g, y_train)
acc_gen = accuracy_score(y_test, lda_gen.predict(x_test_g))

# comparatie 2: lda aplicat pe cele 4 componente principale din acp
pca = PCA(n_components=4)
x_train_pca = pca.fit_transform(x_train_std)
x_test_pca = pca.transform(x_test_std)

lda_pca = LinearDiscriminantAnalysis()
lda_pca.fit(x_train_pca, y_train)
acc_pca = accuracy_score(y_test, lda_pca.predict(x_test_pca))

# tabel si grafic comparativ
df_comparatie = pd.DataFrame({
    "Model": ["LDA (10 var)", "LDA (+ gender)", "PCA (4 comp.) + LDA"],
    "Test_Accuracy": [round(acuratete, 4), round(acc_gen, 4), round(acc_pca, 4)]
})
print("\nComparatie modele:\n", df_comparatie.to_string(index=False))
df_comparatie.to_csv(tables_dir / "lda_comparatie_modele.csv", index=False)

plt.figure(figsize=(8, 5))
sns.barplot(data=df_comparatie, x="Model", y=df_comparatie["Test_Accuracy"] * 100)
for i, val in enumerate(df_comparatie["Test_Accuracy"] * 100):
    plt.text(i, val + 1, f"{val:.1f}%", ha="center")
plt.ylabel("Acuratete (%)")
plt.ylim(0, 75)
plt.title("Comparatie acuratete modele LDA")
plt.tight_layout()
plt.savefig(figures_dir / "lda_comparatie_modele.png", dpi=200)
plt.close()
