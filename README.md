# Body performance Data

## Ce inseamna fiecare coloana in parte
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

## Preprocesarea si curatarea datelor
Setul de date brut (`bodyPerformance.csv`) conține inițial **13.393 de rânduri și 12 coloane** (10 variabile numerice continue, `gender` și variabila țintă `class`).

În urma auditului de calitate și a regulilor de validare fiziologică, nu s-au identificat valori lipsă (`NaN`), dar au fost eliminate **21 de rânduri** invalide:
- **1 duplicat exact**;
- **5 erori de tensiune arterială** (`diastolic <= 0`, `systolic <= 0` sau `diastolic >= systolic`);
- **13 valori 0 imposibile** la testele fizice (`gripForce` sau `broad jump_cm`);
- **2 erori extreme de flexibilitate** (`sit and bend forward_cm > 100` sau `< -40`), păstrând valorile negative moderate valide fiziologic.

**Rezultat:** au rămas **13.372 de rânduri curate** pentru etapele următoare (EDA, ACP și LDA).

## Statistici descriptive si distributii
Pentru cele 10 variabile numerice continue au fost calculate statisticile descriptive (`count`, `mean`, `median`, `std`, `min`, cuartilele `25%`/`50%`/`75%`, `max`, `skewness` și `kurtosis`), rotunjite la 3 zecimale și salvate în `outputs/tables/statistica_descriptiva.csv`.

De asemenea, a fost verificat echilibrul claselor (`class`: A-D)și distribuția genului (`gender`: M/F) pentru a confirma că datele sunt reprezentative pentru etapele de ACP și LDA.

### Distributie class (`class`)
- A    3345
- B    3344
- C    3343
- D    3340

### Distributia genului (`gender`)
- M    8457
- F    4915







