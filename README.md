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

### 1. Matricea de corelație - Concluzii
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

### 2. Distribuția variabilelor pe clase - Concluzii
- **Cele mai discriminative variabile** (care separă cel mai clar clasele `A–D` pentru **LDA**):
- `sit and bend forward_cm` (flexibilitatea) și `sit-ups counts` (abdomenele) prezintă cea mai evidentă separare în trepte: valorile mediane scad constant de la clasa `A` la clasa `D`;
- `broad jump_cm` (săritura în lungime) urmează același trend descrescător de la `A` la `D`, dar cu o suprapunere mai mare între cutii;
- `body fat_%` (procentul de grăsime) are trend invers, clasa `D` ieșind clar în evidență cu valori mai ridicate decât `A`, `B` și `C`.

- **Variabile cu putere mică de separare individuală:** `height_cm`, `diastolic` și `systolic` au distribuții aproape identice între cele patru clase, în timp ce `gripForce`, `weight_kg` și `age` prezintă doar diferențe ușoare și suprapuneri mari.
- **Outlieri:** există valori extreme (puncte izolate în afara mustăților) la majoritatea variabilelor - de exemplu la `body fat_%` în clasa `A` (~78%), la `systolic` (>180) și la `sit and bend forward_cm` în clasa `D` (<-20 cm) - reprezentând cazuri reale neobișnuite.





