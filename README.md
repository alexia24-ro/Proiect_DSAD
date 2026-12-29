# Body performance Data

## Ce înseamna fiecare coloana în parte
- age
- gender
- height_cm – înălțimea persoanei, în centimetri.

- weight_kg – greutatea corporală, în kilograme.

- body fat_% – procentul de grăsime corporală.

- diastolic – tensiunea arterială diastolică (valoarea mică a tensiunii, când inima se relaxează între bătăi), în mmHg.

- systolic – tensiunea arterială sistolică (valoarea mare a tensiunii, când inima pompează sângele), în mmHg.

- gripForce – forța de strângere a mâinii (testată cu dinamometrul), de obicei în kilograme-forță.

- sit and bend forward_cm – test de flexibilitate: persoana stă jos cu picioarele întinse și se apleacă în față; măsoară câți cm trece peste nivelul tălpilor (valorile negative sunt normale dacă nu ajunge la margine).

- sit-ups counts – numărul de abdomene efectuate corect în timpul testului.

- broad jump_cm – săritura în lungime de pe loc, măsurată în centimetri.

- class – categoria finală de performanță fizică (variabila țintă): de la A (cea mai bună performanță) până la D (cea mai slabă).

## Preprocesarea și curațarea datelor
Setul de date brut (`bodyPerformance.csv`) conține inițial **13.393 de rânduri și 12 coloane** (10 variabile numerice continue, `gender` și variabila țintă `class`).

În urma auditului de calitate și a regulilor de validare fiziologică, nu s-au identificat valori lipsă (`NaN`), dar au fost eliminate **21 de rânduri** invalide:
- **1 duplicat exact**;
- **5 erori de tensiune arterială** (`diastolic <= 0`, `systolic <= 0` sau `diastolic >= systolic`);
- **13 valori 0 imposibile** la testele fizice (`gripForce` sau `broad jump_cm`);
- **2 erori extreme de flexibilitate** (`sit and bend forward_cm > 100` sau `< -40`), păstrând valorile negative moderate valide fiziologic.

**Rezultat:** au rămas **13.372 de rânduri curate** pentru etapele următoare (EDA, ACP și LDA).

## Statistici descriptive și distribuții
Pentru cele 10 variabile numerice continue au fost calculate statisticile descriptive (`count`, `mean`, `median`, `std`, `min`, cuartilele `25%`/`50%`/`75%`, `max`, `skewness` și `kurtosis`), rotunjite la 3 zecimale și salvate în `outputs/tables/statistica_descriptiva.csv`.

De asemenea, a fost verificat echilibrul claselor (`class`: A-D)și distribuția genului (`gender`: M/F) pentru a confirma că datele sunt reprezentative pentru etapele de ACP și LDA.

### Distribuție class (`class`)
- A    3345
- B    3344
- C    3343
- D    3340

### Distribuție gen (`gender`)
- M    8457
- F    4915

## Concluzii figuri

### 1. Matricea de corelație 
-  **Corelații pozitiv puternice** (variabile care cresc împreună):
- `gripForce` cu `broad jump_cm` (**0.75**) și `sit-ups counts` cu `broad jump_cm` (**0.75**) - performanța de forță și explozie este strâns legată;
- `height_cm` cu `gripForce` (**0.74**), `weight_kg` (**0.73**) și `broad jump_cm` (**0.68**);
- `weight_kg` cu `gripForce` (**0.70**);
- `diastolic` cu `systolic` (**0.68**), ceea ce este firesc din punct de vedere fiziologic.
- **Corelații negative moderate/puternice** (una crește, cealaltă scade):
- `body fat_%` cu `broad jump_cm` (**-0.68**), `sit-ups counts` (**-0.61**), `gripForce` (**-0.54**) și `height_cm` (**-0.52**) — un procent mai mare de grăsime corporală se asociază cu rezultate mai slabe la probele fizice;
- `age` cu `sit-ups counts` (**-0.54**) și `broad jump_cm` (**-0.44**).
- **Variabile independente față de restul:** `sit and bend forward_cm` (flexibilitatea) are corelații foarte slabe cu majoritatea celorlalte variabile (între **-0.31** și **0.18**), deci aduce o informație unică în analiză.

Aceste corelații confirmă că setul de date este foarte potrivit pentru **ACP**, permițând reducerea dimensionalității fără pierdere semnificativă de informație.

### 2. Distribuția variabilelor pe clase 
- **Cele mai discriminative variabile** (care separă cel mai clar clasele `A–D` pentru **LDA**):
- `sit and bend forward_cm` (flexibilitatea) și `sit-ups counts` (abdomenele) prezintă cea mai evidentă separare în trepte: valorile mediane scad constant de la clasa `A` la clasa `D`;
- `broad jump_cm` (săritura în lungime) urmează același trend descrescător de la `A` la `D`, dar cu o suprapunere mai mare între cutii;
- `body fat_%` (procentul de grăsime) are trend invers, clasa `D` ieșind clar în evidență cu valori mai ridicate decât `A`, `B` și `C`.

- **Variabile cu putere mică de separare individuală:** `height_cm`, `diastolic` și `systolic` au distribuții aproape identice între cele patru clase, în timp ce `gripForce`, `weight_kg` și `age` prezintă doar diferențe ușoare și suprapuneri mari.
- **Outlieri:** există valori extreme (puncte izolate în afara mustăților) la majoritatea variabilelor - de exemplu la `body fat_%` în clasa `A` (~78%), la `systolic` (>180) și la `sit and bend forward_cm` în clasa `D` (<-20 cm) - reprezentând cazuri reale neobișnuite.

## Analiza în componente principale (ACP)

### 1. Teste de adecvare a datelor (KMO, Bartlett, Determinant)
Pe cele 10 variabile numerice standardizate ($N = 13.372$), testele preliminare confirmă că ACP este justificată statistic:

| Test / Indicator | Valoare | Concluzie scurtă |
| :--- | :---: | :--- |
| **KMO global** | **0.735** (`0.7353`) | Adecvare moderată spre bună, acceptabilă pentru ACP. |
| **Bartlett – Chi-pătrat ($\chi^2$)** | **84303.19** | Respingem $H_0$ (matrice identitate); există corelații semnificative. |
| **Bartlett – p-value** | **0.0** ($p < 0.001$) | Semnificație statistică foarte puternică. |
| **Determinant matrice corelație** | **0.0018** (`~0.002`) | Determinantul redus (0,0018) sugerează existența unor relații liniare și a unei anumite redundanțe între variabile, fără ca matricea de corelație să fie singulară. |

- Cele mai bune valori KMO individuale apar la probele fizice de bază (`broad jump_cm`: **0.875**, `gripForce`: **0.845**, `sit-ups counts`: **0.830**, `height_cm`: **0.772**), iar restul rămân peste pragul minim de 0.60 (`sit and bend forward_cm`: 0.669, `age`: 0.645, `systolic`: 0.636, `body fat_%`: 0.610, `weight_kg`: 0.607, `diastolic`: 0.605).

### 2. Varianța explicată și selecția numărului de componente

| Componentă | Valoare proprie ($\lambda$) | Procent varianță (%) | Varianță cumulată (%) | Notă |
| :--- | :---: | :---: | :---: | :--- |
| **PC 1** | 4.19 | 41.91 | 41.91 | Reținută (Kaiser & prag 80%) |
| **PC 2** | 2.06 | 20.63 | 62.54 | Reținută (Kaiser & prag 80%) |
| **PC 3** | 1.21 | 12.14 | 74.68 | Reținută (Kaiser & prag 80%) |
| **PC 4** | 0.79 | 7.90 | 82.58 | Reținută pentru pragul de 80% |
| **PC 5** | 0.64 | 6.42 | 89.00 | Coadă / rezidual |
| **PC 6** | 0.32 | 3.17 | 92.16 | Rezidual |
| **PC 7** | 0.30 | 3.02 | 95.18 | Rezidual |
| **PC 8** | 0.21 | 2.13 | 97.31 | Rezidual |
| **PC 9** | 0.17 | 1.69 | 99.01 | Rezidual |
| **PC 10** | 0.10 | 0.99 | 100.00 | Rezidual |

- **Criteriul Kaiser ($\lambda > 1$):** indică **3 componente** (`PC 1`–`PC 3`), cu **74.68%** din varianța totală.
- **Pragul de 80% varianță explicată:** indică **4 componente** (`PC 1`–`PC 4`), cu **82.58%** din varianța totală (`PC 4` are $\lambda = 0.79 < 1$, deci se menționează explicit că intră prin criteriul de acoperire a informației, nu prin Kaiser).

### 3. Interpretarea componentelor principale (pe baza loadings, $\cos^2$ și contribuții)
- **PC 1 (41.91%) – Capacitate fizică și dezvoltare corporală:** încărcări pozitive mari pe `broad jump_cm` (0.90), `gripForce` (0.89), `height_cm` (0.86), `sit-ups counts` (0.77) și `weight_kg` (0.69), opuse lui `body fat_%` (-0.68) și `age` (-0.42).
- **PC 2 (20.63%) – Profil cardiovascular și vârstă:** dominat de `systolic` (0.74) și `diastolic` (0.73), cu aport secundar de `age` (0.54) și `weight_kg` (0.43).
- **PC 3 (12.14%) – Mobilitate și flexibilitate:** condus de `sit and bend forward_cm` (0.74), alături de componente tensionale (`diastolic` 0.44, `systolic` 0.42).
- **PC 4 (7.90%) – Contrast între vârstă și procentul de grăsime corporală:** contrast între `age` (0.66) și `body fat_%` (-0.48).
- **Calitatea reprezentării ($\cos^2$ total):** Cele patru componente oferă o reprezentare relativ bună a tuturor variabilelor, comunalitățile fiind cuprinse între 0,721 și 0,918.

### 4. Observații pe scoruri și concluzie pentru proiect
- Reprezentarea observațiilor în planul PC1–PC2 indică o tendință de diferențiere în funcție de gen, în timp ce clasele A–D prezintă o suprapunere considerabilă pe primele două componente. Acest rezultat sugerează că primele două componente, deși surprind o parte importantă din variabilitatea totală, nu separă suficient de clar clasele de performanță fizică.
- Fiind o metodă nesupravegheată, **ACP** permite reducerea dimensionalității de la 10 variabile inițiale la 4 componente principale, păstrând 82,58% din variabilitatea totală. Deoarece obiectivul ACP nu este separarea claselor, suprapunerea observată în scatter plot justifică explorarea unei metode supervizate precum LDA (Analiza Discriminantă Liniară), care utilizează etichetele claselor pentru identificarea unor direcții cu putere discriminantă mai mare.
- Exporturile brute (`scores`, `loadings`, `contributii`, `cos2`) rămân în `outputs/`, iar tabelele detaliate pot fi păstrate separat în `docs/pca_summary.md` pentru a nu încărca README-ul.
