# Plan de Proiect: Analiza ACP (PCA) și LDA pe setul de date Body Performance

Acest document definește **structura repository-ului GitHub**, **împărțirea echilibrată a task-urilor pe 3 studenți**, **etapele de lucru**, **structura mini-raportului (`README.md`)** și **întrebările tipice de susținere (defense)**, respectând integral cerințele proiectului.

---

## 1. Rezumatul cerințelor și livrabilele finale

- **Metode alese:**
  1. **ACP (Analiza Componentelor Principale / PCA)** – reducerea dimensionalității și identificarea dimensiunilor latente ale performanței fizice.
  2. **LDA (Analiza Discriminantă Liniară)** – clasificarea indivizilor în cele 4 clase de performanță (`A`, `B`, `C`, `D`) și identificarea variabilelor cu putere discriminantă maximă.
- **Set de date:** `bodyPerformance.csv` (13.393 observații, 12 coloane):
  - **10 variabile numerice continue:** `age`, `height_cm`, `weight_kg`, `body fat_%`, `diastolic`, `systolic`, `gripForce`, `sit and bend forward_cm`, `sit-ups counts`, `broad jump_cm`.
  - **1 variabilă categorială binară:** `gender` (`M` / `F`) – **nu** intră ca atare în ACP (se folosește pentru colorarea graficelor / analiză pe subgrupuri; în LDA se poate testa codificată 0/1 ca experiment comparativ).
  - **1 variabilă țintă (clase pentru LDA):** `class` (`A`, `B`, `C`, `D` – 4 clase echilibrate, `A` = performanță maximă).
- **Livrabile obligatorii (fără PowerPoint):**
  1. **Repository GitHub** cu cod curat, comentat și reproductibil.
  2. **Mini-raport scris** în `README.md` (sau un fișier `REPORT.md` link-uit din `README.md`) cu tabele, grafice integrate și concluzii.
  3. **Susținere orală (Defense)** cu întrebări directe din cod și din rezultate.

---

## 2. Structura recomandată a repository-ului GitHub

```text
body-performance-acp-lda/
├── data/
│   ├── raw/
│   │   └── bodyPerformance.csv          # Setul original nemodificat
│   └── processed/
│       ├── body_clean.csv               # Datele curățate (fără anomalii/duplicate)
│       ├── body_scaled_pca.csv          # Datele standardizate pentru ACP
│       └── splits/                      # Train/Test splits stratificate pentru LDA
├── src/                                 # (sau notebooks/ dacă lucrați în Jupyter)
│   ├── 01_eda_preprocessing.py          # Student 1
│   ├── 02_acp_analysis.py               # Student 2
│   └── 03_lda_analysis.py               # Student 3
├── outputs/
│   ├── figures/                         # Grafice salvate PNG/SVG pentru README
│   └── tables/                          # Tabele CSV (KMO, loadings, confusion matrix etc.)
├── requirements.txt                     # Biblioteci Python (sau pachete R)
└── README.md                            # Mini-raportul proiectului (cu grafice și concluzii)
```

> **Sfat GitHub pentru nota la echipă:** Fiecare student trebuie să lucreze pe branch propriu (ex. `feat/preprocessing`, `feat/acp`, `feat/lda`) și să facă Pull Request în `main`, cu commit-uri clare. Profesorul verifică adesea istoricul de commit-uri (`Insights -> Contributors`).

---

## 3. Împărțirea task-urilor pe 3 studenți

Împărțirea este gândită astfel încât **fiecare student să scrie cod substanțial**, să aibă **teste statistice clare** și să poată răspunde fără probleme la întrebările din cod la susținere.

### Student 1 — Pregătirea datelor, Curățare, EDA & Integrare Repo/Raport
**Fișier principal:** `src/01_eda_preprocessing.py` (sau `.ipynb`) + configurare repo & asamblare `README.md`

**Responsabilități concrete:**
1. **Setup repository GitHub:** crearea structurii de foldere, `.gitignore`, `requirements.txt` (ex. `pandas`, `numpy`, `scipy`, `scikit-learn`, `statsmodels`, `factor-analyzer`, `pingouin`, `matplotlib`, `seaborn`).
2. **Audit de calitate și curățare date (atenție la capcanele specifice acestui dataset!):**
   - Verificare valori lipsă (`NaN`) și rânduri duplicate (eliminare duplicate exacte).
   - Detectare și tratare **erori fiziologice / de introducere date**:
     - Tensiune imposibilă: `diastolic <= 0` sau `systolic <= 0`, respectiv cazuri unde `diastolic >= systolic`.
     - Valori nule imposibile la teste fizice: `gripForce == 0`, `broad jump_cm == 0`.
     - **Atenție la `sit and bend forward_cm`:** valorile negative *moderate* (ex. `-20 cm` până la `0 cm`) sunt **valide** fiziologic (persoana nu ajunge la nivelul de referință al cutiei de flexibilitate). Se elimină doar erorile extreme (ex. valori imposibile > `100 cm` sau < `-40 cm`).
   - Analiza **outlierilor** (metoda IQR + Z-score + opțional distanța Mahalanobis pentru outlieri multivariați) și documentarea exactă a câtorva rânduri eliminate (câte rânduri aveam înainte vs. după curățare).
3. **Analiză Exploratorie (EDA):**
   - Tabel cu statistici descriptive (medie, mediană, abatere standard, min, max, skewness, kurtosis) pe cele 10 variabile numerice.
   - Verificarea echilibrului claselor `class` (`A, B, C, D`) și a distribuției `gender`.
   - Grafice EDA salvate în `outputs/figures/`:
     - Distribuții / Boxplot-uri per clasă (`A–D`) pentru cele mai relevante variabile.
     - **Matricea de corelații (Heatmap)** pentru cele 10 variabile numerice (justifică necesitatea ACP!).
   - Teste de normalitate univariată (Shapiro-Wilk pe eșantion / Kolmogorov-Smirnov / Q-Q plots) — necesare ca referință pentru LDA.
4. **Standardizare și pregătire fișiere pentru colegi:**
   - Export `data/processed/body_clean.csv` (date curățate, nestandardizate).
   - Export `data/processed/body_scaled_pca.csv` (date standardizate Z-score: medie 0, deviație 1, necesare pentru ACP deoarece variabilele au unități diferite: cm, kg, %, mmHg, număr repetări).
   - Explicarea clară în cod a faptului că **pentru LDA standardizarea se face strict după împărțirea Train/Test** (`fit` pe train, `transform` pe test) pentru a evita *data leakage*.
5. **Redactare în raport:** Secțiunile *Introducere*, *Descrierea datelor*, *Curățare & EDA* + integrarea finală a întregului `README.md`.

---

### Student 2 — Analiza Componentelor Principale (ACP / PCA)
**Fișier principal:** `src/02_acp_analysis.py` (sau `.ipynb`)

**Responsabilități concrete:**
1. **Verificarea adecvării datelor pentru ACP (teste obligatorii):**
   - **Testul KMO (Kaiser-Meyer-Olkin)** global și individual (MSA per variabilă) — interpretare (valori > 0.70 bune, > 0.80 foarte bune).
   - **Testul de sfericitate Bartlett** (ipoteza nulă $H_0$: matricea de corelații este matricea identitate; verificăm $p < 0.05$).
   - Verificarea determinantului matricei de corelații ($\det(R) > 0$, fără singularitate).
2. **Aplicarea ACP pe matricea de corelații (date standardizate):**
   - Calculul **valorilor proprii (eigenvalues)**, procentului de varianță explicată individual și cumulat.
   - Alegerea și justificarea numărului optim de componente principale folosind toate cele 3 criterii:
     - **Criteriul Kaiser** ($\lambda_k > 1$).
     - **Scree Plot** (metoda cotului / Cattell).
     - **Pragul varianței cumulate** (ex. $\ge 75\% - 80\%$).
3. **Interpretarea componentelor și calitatea reprezentării:**
   - Calculul **matricei de corelații factoriale (loadings)** dintre variabilele originale și componentele reținute.
   - **Denumirea și interpretarea economică/biometrică a fiecărei componente** (ex: *PC1 – Dimensiune corporală & forță*, *PC2 – Performanță atletică & flexibilitate / compoziție corporală*, *PC3 – Profil cardiovascular / tensiune arterială*).
   - Calculul **comunalităților ($h^2$)** (cât din varianța fiecărei variabile este păstrată de componentele reținute) și al **contribuțiilor / $\cos^2$**.
   - *(Opțional, bonus apreciat)* Comparație cu **rotație Varimax** (pentru interpretabilitate și mai clară a factorilor).
4. **Vizualizări cheie salvate în `outputs/figures/`:**
   - **Scree Plot** (cu linia Kaiser la $\lambda = 1$ și curba varianței cumulate).
   - **Cercul corelațiilor** (PC1 vs. PC2 și PC1 vs. PC3).
   - **Heatmap al loadings-urilor** (variabile × componente).
   - **Biplot / Scatter plot al scorurilor principale** (PC1 vs. PC2), colorat după `class` (`A, B, C, D`) și separat după `gender` (pentru a vedea vizual cât de bine separă ACP clasele înainte de LDA!).
5. **Export rezultate & redactare raport:**
   - Salvarea scorurilor principale (`outputs/tables/pca_scores.csv`) pentru a permite Studentului 3 testarea opțională *LDA pe scoruri ACP*.
   - Redactarea completă a secțiunii **Analiza ACP** din `README.md`.

---

### Student 3 — Analiza Discriminantă Liniară (LDA) & Validare Modele
**Fișier principal:** `src/03_lda_analysis.py` (sau `.ipynb`)

**Responsabilități concrete:**
1. **Verificarea ipotezelor specifice LDA (teste obligatorii):**
   - **Multicoliniaritate (VIF – Variance Inflation Factor):** verifică dacă există variabile redundante sever (ex. `height_cm`, `weight_kg`, `body fat_%`).
   - **Testul Box's M** pentru omogenitatea matricelor de varianță-covarianță între clasele `A, B, C, D`. *(Notă importantă: pe $N > 13.000$, Box's M respinge frecvent $H_0$ cu $p < 0.001$ chiar și la diferențe mici — acesta este un motiv excelent să compari **LDA** cu **QDA – Quadratic Discriminant Analysis**!)*
   - Verificarea separării mediilor pe clase (**ANOVA univariată / testul F** pentru fiecare predictor, arătând ce variabile diferă semnificativ între clase).
2. **Pregătirea modelării fără data leakage:**
   - Împărțire stratificată **Train / Test (80% / 20%)** pe `class`.
   - Construirea unui `Pipeline` (`StandardScaler` + `LinearDiscriminantAnalysis`) astfel încât scalarea să fie învățată exclusiv pe `Train`.
3. **Antrenarea și interpretarea funcțiilor discriminante (LDA):**
   - Cum avem 4 clase (`A, B, C, D`), rezultă **3 funcții discriminante** (`LD1`, `LD2`, `LD3`).
   - Calculul și interpretarea:
     - **Proporției varianței discriminate** de fiecare funcție (`explained_variance_ratio_`).
     - **Testului Wilks' Lambda ($\Lambda$)** și testului **Chi-pătrat / F** pentru semnificația statistică a funcțiilor discriminante + **corelațiile canonice**.
     - **Coeficienților standardizați** și ai **matricei de structură (structure matrix)** — care variabile determină cel mai puternic trecerea de la clasa `D` la clasa `A` (de ex. `sit-ups counts`, `sit and bend forward_cm`, `body fat_%`, `broad jump_cm`).
4. **Evaluarea riguroasă a acurateței (teste de validare):**
   - **Matricea de confuzie** pe setul de test (absolută și normalizată pe rânduri) — analiza erorilor (ex. se confundă mai des `B` cu `C` decât `A` cu `D`?).
   - Metrici: **Accuracy**, **Precision**, **Recall**, **F1-score** (per clasă + macro/weighted average), **Cohen's Kappa**.
   - **Stratified K-Fold Cross-Validation** (5-fold sau 10-fold) cu media și deviația standard a acurateței (confirmă stabilitatea modelului!).
   - **Curbe ROC & scoruri AUC (One-vs-Rest)** pentru cele 4 clase.
   - **Experimente comparative (plus-valoare mare la notă):**
     1. LDA **fără `gender`** vs. LDA **cu `gender` (0/1)** — arată cu cât crește acuratețea (în sport, baremele diferă după gen!).
     2. **LDA vs. QDA** (justificat direct de rezultatul testului Box's M).
     3. **LDA pe variabilele originale** vs. **LDA pe componentele principale (ACP)** de la Studentul 2 — concluzie excelentă care leagă cele două jumătăți ale proiectului!
5. **Vizualizări cheie salvate în `outputs/figures/`:**
   - **Scatter plot LD1 vs. LD2** cu centroizii celor 4 clase și frontierele de decizie.
   - **Heatmap Matrice de Confuzie** (Test set).
   - **Curbe ROC multi-clasă (OvR)**.
   - **Grafic comparativ acuratețe** (LDA vs. LDA+gender vs. QDA vs. PCA+LDA).
6. **Redactare în raport:** Secțiunea **Analiza LDA**, comparația modelelor și **Concluziile finale** din `README.md`.

---

## 4. Etapele de lucru (Plan cronologic în 5 faze)

| Faza | Perioadă orientativă | Activități principale | Responsabil | Punct de control (Deliverable) |
| :--- | :--- | :--- | :--- | :--- |
| **Faza 1: Setup & Curățare** | Zilele 1–2 | Creare repo GitHub, audit date, curățare anomalii/duplicate, EDA, standardizare, export CSV-uri curate | **Student 1** *(cu feedback de la 2 & 3)* | `01_eda_preprocessing.py` rulat fără erori + `body_clean.csv` & `body_scaled_pca.csv` în repo |
| **Faza 2: Analize de bază (în paralel)** | Zilele 3–5 | **S2:** KMO, Bartlett, ACP, selecție componente, loadings, grafice ACP.<br>**S3:** VIF, Box's M, ANOVA, Train/Test split, LDA, Wilks' Lambda, metrici de bază. | **Student 2** (ACP)<br>**Student 3** (LDA) | Scripturile `02_acp_analysis.py` și `03_lda_analysis.py` funcționale pe branch-urile lor |
| **Faza 3: Validare & Integrare** | Zilele 6–7 | Cross-validation, ROC-AUC, comparație LDA vs. QDA vs. PCA+LDA; verificare că toate graficele sunt lizibile (titluri, axe, legende clare). | **Toți 3** *(S3 + S2 leagă PCA cu LDA; S1 face review)* | Toate imaginile PNG în `outputs/figures/` și tabelele în `outputs/tables/` |
| **Faza 4: Mini-Raport (`README.md`)** | Zilele 8–9 | Fiecare scrie secțiunea sa în `README.md`, inserează tabelele și imaginile; Student 1 uniformizează stilul și face merge final în `main`. | **Toți 3** *(coordonare S1)* | `README.md` complet, afișat curat pe GitHub (verificat vizual în browser!) |
| **Faza 5: Pregătire Defense** | Ziua 10 | Fiecare citește și codul colegilor; simulare de 15–20 min cu întrebări din cod și interpretări statistice. | **Toți 3** | Toată echipa știe să explice orice bloc de cod și orice test statistic |

---

## 5. Structura mini-raportului (`README.md`)

Aceasta este structura exactă pe care o puteți copia în `README.md` (documentația cerută de profesor):

```markdown
# Analiza Performanței Fizice prin ACP și LDA (`Body Performance`)

**Echipa:** Student 1, Student 2, Student 3  
**Disciplina:** [Numele materiei]  
**Tehnologii:** Python (pandas, scikit-learn, statsmodels, factor_analyzer, seaborn) / R

---

## 1. Obiectivul proiectului și descrierea setului de date
- Scopul analizei (reducerea dimensionalității prin ACP + clasificarea claselor A–D prin LDA).
- Sursa datelor (`bodyPerformance.csv`), dimensiunea inițială (13.393 × 12) și tabel cu descrierea variabilelor (nume, tip, unitate de măsură, rol în analiză).

## 2. Preprocesarea datelor și Analiza Exploratorie (EDA)
- **Curățarea datelor:** valori lipsă, duplicate eliminate, erori fiziologice corectate/eliminate (tensiune, valori 0 imposibile, outlieri extremi la flexibilitate) + numărul final de observații.
- **Statistici descriptive:** tabel sumar (medie, SD, min, max, asimetrie) + distribuția claselor `A, B, C, D`.
- **Analiza corelațiilor:** imagine *Heatmap Corelații* + observații cheie (ce grupuri de variabile sunt corelate și de ce justifică aplicarea ACP).
- **Standardizarea:** justificarea aplicării Z-score (unități diferite de măsură) și separarea strictă Train/Test pentru LDA.

## 3. Analiza Componentelor Principale (ACP / PCA)
- **Verificarea aplicabilității:** rezultatele testului **KMO** (global + per variabilă) și **Testul Bartlett** ($\chi^2$, $p$-value).
- **Selecția numărului de componente:** tabel cu valori proprii (eigenvalues), % varianță explicată și cumulată + graficul **Scree Plot** (Criteriul Kaiser + metoda cotului).
- **Interpretarea componentelor:** tabel cu **loadings** și **comunalități ($h^2$)** + graficul **Cercul corelațiilor**; denumirea clară a fiecărei componente reținute.
- **Vizualizarea observațiilor:** graficul **Biplot / PC1 vs. PC2** colorat după `class` (`A–D`) și comentariu privind separarea vizuală a claselor.

## 4. Analiza Discriminantă Liniară (LDA)
- **Verificarea ipotezelor:** rezultate **VIF** (multicoliniaritate), **ANOVA** (diferențe semnificative între medii) și **Testul Box's M** (omogenitatea covarianțelor).
- **Funcțiile discriminante:** tabel cu `LD1`, `LD2`, `LD3` (varianță explicată, corelație canonică, **Wilks' Lambda**, $p$-value).
- **Interpretarea puterii discriminante:** tabel cu coeficienții standardizați și *structure matrix* (top variabile care diferențiază clasele `A–D`).
- **Vizualizarea separării:** grafic **LD1 vs. LD2** cu centroizii claselor.
- **Validarea și evaluarea performanței:**
  - Matricea de confuzie (imagine) + tabel cu Accuracy, Precision, Recall, F1-score per clasă.
  - Rezultate **Stratified K-Fold Cross-Validation** (medie ± SD).
  - Grafic **ROC-AUC (One-vs-Rest)**.
- **Analiză comparativă:** tabel comparativ `LDA (10 var)` vs. `LDA (+ gender)` vs. `QDA` vs. `PCA + LDA`.

## 5. Concluzii finale și limitări
- Sinteza principalelor descoperiri din ACP (câte dimensiuni latente descriu performanța fizică).
- Sinteza rezultatelor LDA (cât de precis putem prezice clasa, unde apar confuziile – ex. între clasele adiacente `B` și `C`, impactul genului și al neliniarității QDA).
- Limitări ale datelor și direcții viitoare.

## 6. Cum se rulează proiectul (Reproductibilitate)
- Comenzi exacte de instalare (`pip install -r requirements.txt`) și rulare în ordine a celor 3 scripturi.
```

---

## 6. Pregătire pentru Defense (Întrebări probabile din cod)

Deoarece nota finală depinde direct de întrebările din cod, fiecare membru trebuie să știe să răspundă la întrebările din zona sa **și** la 2–3 întrebări generale despre proiect:

### Întrebări pentru Student 1 (Preprocesare & EDA)
1. *De ce ați standardizat datele înainte de ACP și ce s-ar fi întâmplat dacă nu o făceați?* (Variabilele cu varianță numerică mare, precum `broad jump_cm` sau `height_cm`, ar fi dominat artificial PC1.)
2. *De ce nu ați eliminat toate valorile negative din `sit and bend forward_cm`?* (Pentru că scorul negativ la testul de flexibilitate este o măsurătoare validă, nu o eroare.)
3. *De ce nu e corect să aplicăm `StandardScaler().fit_transform()` pe tot setul de date înainte de `train_test_split()` pentru LDA?* (Introduce *data leakage* — media și abaterea standard din test „scapă” în antrenare.)

### Întrebări pentru Student 2 (ACP)
1. *Ce măsoară concret testul KMO și testul Bartlett? Cum ar fi arătat rezultatele dacă variabilele erau independente?* (KMO < 0.50, Bartlett nesemnificativ $p > 0.05$, ACP nu ar avea sens.)
2. *Cum ați ales numărul de componente principale? Unde se vede asta în cod?* (Arătați calculul `explained_variance_` / criteriul Kaiser $\lambda > 1$, Scree Plot și varianța cumulată.)
3. *Care este diferența dintre `pca.components_` (vectori proprii) și loadings (corelațiile variabile-componente)?* (`loadings = components.T * sqrt(explained_variance_)`.)
4. *De ce nu am inclus variabila `class` sau `gender` direct în ACP?* (ACP este metodă nesupervizată pentru variabile numerice continue; includerea lui `class` ar vicia reducerea dimensionalității.)

### Întrebări pentru Student 3 (LDA & Validare)
1. *De ce rezultă exact 3 funcții discriminante și nu 4 sau 10?* (Numărul maxim de funcții discriminante este $\min(k - 1, p) = \min(4 - 1, 10) = 3$.)
2. *Ce înseamnă rezultatul testului Wilks' Lambda din codul vostru?* (Valori cât mai aproape de 0 indică o putere mare de discriminare între clase; $p < 0.05$ confirmă că separarea nu este întâmplătoare.)
3. *Dacă Box's M a respins egalitatea matricelor de covarianță, de ce mai este utilă LDA și ce a arătat comparația cu QDA?* (Box's M este foarte sensibil la eșantioane mari; comparația empirică LDA vs. QDA pe setul de test arată dacă diferența de covarianțe afectează efectiv acuratețea.)
4. *Cum interpretați matricea de confuzie — care clase se confundă cel mai des și de ce?* (Clasele adiacente `B` și `C` au profile fizice apropiate, spre deosebire de extremele `A` și `D`.)
5. *De ce diferă rezultatul `PCA + LDA` față de `LDA` pe variabilele originale?* (ACP maximizează varianța totală fără să țină cont de `class`, deci o componentă aruncată poate conține informație utilă pentru discriminare.)
