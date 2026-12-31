<h1 align="center">Healthcare Data Analytics: Hospital Stay, Readmissions &amp; Resource Utilization</h1>

<p align="center">
  <strong>End-to-end healthcare analytics &bull; Local data engineering &bull; Interactive BI</strong>
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3776AB?style=flat-square&amp;logo=python&amp;logoColor=white" />
  <img alt="Pandas" src="https://img.shields.io/badge/Pandas-150458?style=flat-square&amp;logo=pandas&amp;logoColor=white" />
  <img alt="Jupyter" src="https://img.shields.io/badge/Jupyter-F37626?style=flat-square&amp;logo=jupyter&amp;logoColor=white" />
  <img alt="PostgreSQL" src="https://img.shields.io/badge/PostgreSQL-4169E1?style=flat-square&amp;logo=postgresql&amp;logoColor=white" />
  <img alt="Docker" src="https://img.shields.io/badge/Docker-2496ED?style=flat-square&amp;logo=docker&amp;logoColor=white" />
  <img alt="Power BI" src="https://img.shields.io/badge/Power%20BI-F2C811?style=flat-square" />
  <img alt="Dataset-CC BY 4.0" src="https://img.shields.io/badge/Dataset-CC%20BY%204.0-64748B?style=flat-square" />
</p>

<p align="center">
  <a href="#executive-summary">Key findings</a> &nbsp;&middot;&nbsp;
  <a href="#system-architecture">Architecture</a> &nbsp;&middot;&nbsp;
  <a href="#2-dataset-and-data-preparation">Data dictionary</a> &nbsp;&middot;&nbsp;
  <a href="#10-power-bi-dashboard">Dashboard</a> &nbsp;&middot;&nbsp;
  <a href="#11-reproduction-guide">Run locally</a>
</p>

<hr />

**An encounter-level analysis of 101,766 hospitalizations involving patients with diabetes across 130 US hospitals and integrated delivery networks (1999–2008).**

This project integrates Python, descriptive statistics, PostgreSQL, Docker and Power BI to convert historical hospital records into interpretable operational indicators through a reproducible local data pipeline. It is a portfolio project by **Juan Arturo Zavaleta Cavero**, Biomedical Engineer.

> [!NOTE]
> **Project status:** Local end-to-end implementation: Python EDA, containerized batch ETL, PostgreSQL relational database and Power BI Desktop reporting. Cloud deployment is a possible future extension.

## Executive summary

<table width="100%">
  <tr>
    <td align="center" width="25%"><sub>HOSPITAL ENCOUNTERS</sub><br /><strong>101,766</strong></td>
    <td align="center" width="25%"><sub>UNIQUE PATIENTS</sub><br /><strong>71,518</strong></td>
    <td align="center" width="25%"><sub>MEAN LENGTH OF STAY</sub><br /><strong>4.40 days</strong></td>
    <td align="center" width="25%"><sub>EARLY READMISSION</sub><br /><strong>11.39%</strong></td>
  </tr>
  <tr>
    <td align="center"><sub>TOTAL HOSPITAL DAYS</sub><br /><strong>447,362</strong></td>
    <td align="center"><sub>ELIGIBLE ENCOUNTERS</sub><br /><strong>99,343</strong></td>
    <td align="center"><sub>EARLY READMISSIONS</sub><br /><strong>11,314</strong></td>
    <td align="center"><sub>95% CI · READMISSION</sub><br /><strong>11.15–11.62%</strong></td>
  </tr>
</table>

<details>
<summary><strong>View all reference indicators and units</strong></summary>

| Indicator | Result |
| --- | ---: |
| Hospital encounters | 101,766 |
| Unique patients | 71,518 |
| Total hospital days | 447,362 |
| Mean length of stay (LOS) | 4.40 days |
| Median LOS | 4 days |
| Mean laboratory procedures per encounter | 43.10 |
| Mean non-laboratory procedures per encounter | 1.34 |
| Mean distinct medications per encounter | 16.02 |
| Eligible encounters for early readmission | 99,343 |
| Recorded early readmissions | 11,314 |
| Recorded early readmission proportion | **11.39%** (95% CI: 11.15–11.62%) |

</details>

**Main findings**

- **Hospital stay:** The mean LOS generally increased with age. The 80–89 age group had the longest mean stay (4.81 days), whereas the 70–79 age group accounted for the largest number of hospital days (119,675).
- **Resource demand:** The 70–79 age group accounted for approximately one quarter of all recorded laboratory procedures, non-laboratory procedures and medication counts. In contrast, laboratory procedures per hospital day were highest among the youngest group.
- **Readmission:** Previous inpatient visits showed a particularly strong descriptive gradient: 8.59% early readmission among encounters with no prior inpatient visits versus 37.13% among those with five or more.
- **Operational heterogeneity:** Emergency admissions had the highest laboratory procedure average among the three main admission types; elective admissions had the highest non-laboratory procedure and distinct-medication averages.

<hr />

## System architecture

<p align="center">
  <a href="reports/architecture/system_architecture.png"><img src="reports/architecture/system_architecture.png" alt="Local end-to-end healthcare analytics architecture" width="920" /></a>
  <br /><sub>Local end-to-end healthcare analytics architecture · Click to open full resolution</sub>
</p>

The system separates **exploratory analysis**, **batch data processing**, **relational storage**, and **interactive reporting**. Docker Compose coordinates two services on the same local network. Data and database state are stored outside the temporary ETL container.

| Layer | Technology / component | Responsibility |
| --- | --- | --- |
| Source | UCI CSV and official ID mapping | Original encounter records and administrative code descriptions; read-only inside ETL |
| Processing | Python, Pandas, NumPy | Extract, clean, derive features and validate the 28-column dataset |
| Orchestration | Docker Compose, Dockerfile | Build the ETL image, start PostgreSQL and run ETL after a database health check |
| Staging | PostgreSQL: `staging.encounters_clean` | Preserve the cleaned encounter-level dataset before relational loading |
| Analytics | PostgreSQL: `analytics.*` | Relate encounters to patients and administrative lookup tables |
| Serving | `analytics.v_encounters` | Join encounter data to human-readable descriptions for reporting |
| Exploration | Jupyter, Matplotlib | Descriptive statistics, figures, uncertainty and sensitivity analysis from the processed CSV |
| BI | Power BI Desktop (Import mode) | Interactive KPIs, comparisons and filters |
| Persistence | Host CSV directory and Docker volume | Retain data when containers stop or are recreated |

### Execution model

- The ETL container is a **short-lived batch job**: it reads the raw CSV and mapping file, transforms the data, checks integrity, then loads PostgreSQL. It exits when the job completes. The original data and processing code are retained.
- PostgreSQL is a **long-running service**. Its `postgres_data` volume persists database contents outside the container. The database can be stopped when not needed; restarting it does not require re-running ETL.
- The Python ETL container connects to `db:5432` on the Compose network. Power BI Desktop on the host connects to `localhost:5433`, mapped to PostgreSQL's internal port 5432.
- The ETL validates the reference dataset and performs a full refresh of six project-owned tables in one database transaction. Failed SQL or validation operations roll back the database changes. The processed CSV is published after database commit; the database and filesystem do not share one transaction.
- Power BI imports the view rather than querying it continuously. Its imported data remain usable offline. Refresh the report manually after changes to the source.
- This is a local, fixed-dataset batch architecture. Cloud infrastructure, automatic scheduling, real-time ingestion and machine learning are not implemented.

### Relational schema

`staging.encounters_clean` contains 28 columns. `analytics.encounters` contains 25 columns, retaining original IDs and excluding the three repeated administrative descriptions. The four lookup tables use primary keys; encounters reference them through foreign keys.

| Table / view | Grain and relationships |
| --- | --- |
| `analytics.encounters` | One hospital encounter; primary key `encounter_id`; four foreign keys |
| `analytics.patients` | One unique patient; primary key `patient_nbr`; one-to-many with encounters |
| `analytics.admission_types` | One observed admission type code; primary key `admission_type_id` |
| `analytics.admission_sources` | One observed admission source code; primary key `admission_source_id` |
| `analytics.discharge_types` | One observed discharge disposition code; primary key `discharge_disposition_id` |
| `analytics.v_encounters` | One row per encounter; joins the three descriptive lookup tables, with the patient ID retained |

The table design reduces repeated administrative labels while keeping encounter-level demographic and clinical information. A view is a saved SQL query, not a second independent dataset. The relational model preserves the original grain to avoid inflating encounter counts.


## 1. Business problem

Hospital operations teams need to distinguish the groups that stay longest, generate the greatest cumulative demand for resources and exhibit higher recorded early readmission proportions.

### Analytical questions

1. How does length of stay vary by age, admission type and primary diagnosis?
2. Which groups have higher recorded early readmission proportions, considering age, LOS and previous hospitalizations?
3. How do laboratory procedures, non-laboratory procedures and distinct medication counts vary by age, LOS, admission type and primary diagnosis?

**Intended audience:** hospital operations managers, healthcare data analysts and quality improvement teams. This is an exploratory and educational analysis, not a clinical decision-support system.

## 2. Dataset and data preparation

**Source:** [Diabetes 130-US Hospitals for Years 1999–2008 — UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/296/diabetes+130-us+hospitals+for+years+1999-2008), [dataset DOI](https://doi.org/10.24432/C5230J). Dataset license: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

The original dataset contains 101,766 encounters and 50 columns. Each row represents a hospital encounter rather than a unique patient. Inclusion criteria select hospitalizations involving diabetes, laboratory testing, medication administration and stays between 1 and 14 days. This is not a sample of all hospital encounters.

The original variables were reduced to 20 relevant fields without removing encounters. Administrative identifiers were decoded using `IDS_mapping.csv`, while original identifiers and diagnosis codes were preserved. Quantitative variables were converted to numeric types, and derived variables were created for age grouping, previous visits and recorded early readmission.

### Data integrity checks

| Check | Result |
| --- | ---: |
| Missing encounter IDs | 0 |
| Missing patient IDs | 0 |
| Repeated encounter IDs | 0 |
| Duplicate rows | 0 |
| Negative quantitative values | 0 |
| LOS outside 1–14 days | 0 |

Repeated encounters for the same patient are valid observations. `encounter_id` is the encounter-level primary key; `patient_nbr` supports linking encounters and accounting for repeated observations. The average was approximately 1.42 encounters per patient. Missing demographic or diagnosis information was not imputed, since valid LOS and resource observations can still contribute to the analysis. Unknown administrative categories were retained.

### 2.1 Data dictionary: selected source variables

The **unit of observation is one hospital encounter**. A patient may have multiple encounters. The statistical type describes the meaning of a variable; the storage type describes how the value should be represented in Python or SQL. Numeric-looking codes are not quantitative measurements.

| Variable | Definition and interpretation | Statistical type | Storage type / unit |
| --- | --- | --- | --- |
| `encounter_id` | Unique identifier for the current hospital encounter; primary key. | Identifier (nominal) | Text or exact integer ID |
| `patient_nbr` | Patient identifier; links encounters belonging to the same person. | Identifier (nominal) | Text or exact integer ID |
| `age` | Patient age interval, e.g., `[20-30)` means age 20 to under 30 years. Exact age is unavailable. | Ordinal categorical | Text / age interval |
| `gender` | Recorded gender category, including unknown/invalid values if present. | Nominal categorical | Text |
| `race` | Recorded race category; unknown values are not imputed. | Nominal categorical | Text, nullable |
| `admission_type_id` | Administrative type of admission, e.g., emergency, urgent or elective. | Nominal categorical | Code |
| `admission_source_id` | Administrative source or referral route, e.g., physician referral or emergency room. | Nominal categorical | Code |
| `discharge_disposition_id` | Recorded status or destination at discharge, e.g., home, transfer, death or hospice. | Nominal categorical | Code |
| `time_in_hospital` (LOS) | Number of days in the current hospital encounter. The dataset includes LOS of 1–14 days. | Discrete quantitative | Integer / days |
| `num_lab_procedures` | Count of laboratory procedures in the current encounter. | Discrete quantitative | Integer / procedures |
| `num_procedures` | Count of non-laboratory procedures in the current encounter. | Discrete quantitative | Integer / procedures |
| `num_medications` | Number of distinct generic medication names recorded for the current encounter, not the number of doses. | Discrete quantitative | Integer / distinct medications |
| `number_outpatient` | Number of outpatient visits in the year preceding the current encounter. | Discrete quantitative | Integer / visits in previous year |
| `number_emergency` | Number of emergency visits in the year preceding the current encounter. | Discrete quantitative | Integer / visits in previous year |
| `number_inpatient` | Number of inpatient visits (hospitalizations) in the year preceding the current encounter. This is the **inpatient history** variable. | Discrete quantitative | Integer / prior inpatient visits |
| `diag_1` | First (primary) diagnosis recorded for the encounter, represented by an original ICD-9 diagnosis code. | Nominal categorical | Text, nullable |
| `diag_2` | Second diagnosis code recorded for the encounter. | Nominal categorical | Text, nullable |
| `diag_3` | Third diagnosis code recorded for the encounter. | Nominal categorical | Text, nullable |
| `number_diagnoses` | Number of diagnoses entered for the encounter. Not limited to the three individual diagnosis columns. | Discrete quantitative | Integer / diagnoses |
| `readmitted` | Recorded subsequent readmission category: `<30` (early), `>30` (later), or `NO` (no recorded readmission). | Nominal categorical outcome | Text |

**Why preserve codes as text?** A diagnosis code such as `250.00` is an identifier, not a quantity. Arithmetic on codes is meaningless; decimal formatting and any letter prefixes must be preserved. Administrative codes are decoded with the official mapping file. 

**Timeline of the variables**

```text
Prior 12 months            Current encounter             Discharge             Recorded subsequent outcome
----------------------    ---------------------------   ------------------    ----------------------------
number_outpatient     --> admission_type / source   --> discharge status  --> readmitted
number_emergency          age / diagnoses / LOS                              <30, >30, or NO
number_inpatient          laboratory procedures
                          non-laboratory procedures
                          distinct medications
```

Inpatient history is not the number of future readmissions, nor the count of rows for a patient in this dataset. It describes prior inpatient visits in the preceding year, as explicitly recorded in `number_inpatient`. For example, `number_inpatient = 3` means three prior inpatient visits; the current encounter is not one of those three. A recorded early readmission is an outcome after the current encounter.

### 2.2 Data dictionary: derived and decoded variables

The following transformations support the analysis. They do not add new clinical observations or change the number of encounters in the main dataset. The first eight derived/decoded fields are stored in the 28-column CSV; the final three (eligibility, inpatient history group and diagnosis group) are analytical variables created in EDA, not additional persisted fields.

| Variable | Definition / transformation | Statistical type | Storage type / unit |
| --- | --- | --- | --- |
| `admission_type` | Description obtained by looking up `admission_type_id` in the official mapping. | Nominal categorical | Text |
| `admission_source` | Description obtained by looking up `admission_source_id`. | Nominal categorical | Text |
| `discharge_disposition` | Description obtained by looking up `discharge_disposition_id`. | Nominal categorical | Text |
| `age_group` | Broader age interval: 0–19, 20–39, 40–59, 60–79 or 80+. The original age intervals are retained for the plots. | Ordinal categorical | Text |
| `readmitted_30d` | 1 if `readmitted == "<30"`; 0 if `readmitted == ">30"` or `"NO"`. | Binary categorical indicator | Integer 0/1 |
| `previous_visits` | `number_outpatient + number_emergency + number_inpatient`. Sum of recorded prior-year visit counts, without implying unique visits across settings. | Discrete quantitative | Integer / summed visits |
| `previous_inpatient_flag` | 1 if `number_inpatient > 0`; 0 otherwise. | Binary categorical indicator | Integer 0/1 |
| `lab_procedures_per_day` | `num_lab_procedures / time_in_hospital` for one encounter. | Continuous quantitative ratio | Float / procedures per hospital day |
| `eligible_readmission` | True unless discharge disposition ID is 11, 13, 14, 19 or 20 (death/hospice). Used in the EDA eligibility audit; all encounters remain in the main dataset. | Binary categorical indicator | Boolean |
| `previous_inpatient_group` | Bins of `number_inpatient`: 0, 1, 2, 3–4, 5+. Created in the eligible readmission cohort. | Ordinal categorical | Ordered category |
| `diagnosis_group` | Twelve most frequent known primary diagnosis codes kept individually; remaining known codes pooled as Other known codes; missing codes remain Unknown. Created in EDA. | Nominal categorical | Text |

The broader age and history groups are analytical choices, not official clinical risk categories. Grouping rare history counts permits more interpretable comparisons without discarding those encounters.

### 2.3 Indicator definitions and formulas

Let $G$ be a selected set of encounters (for example, all encounters aged 70–79). Let $n_G$ be the number of encounters in $G$, $L_i$ the LOS for encounter $i$, and $R_i$ the count of a particular resource for encounter $i$. Let $E_G$ be the readmission-eligible subset of $G$.

The main LOS and resource metrics use all valid encounters in the corresponding group; readmission metrics use only eligible encounters. Observations in this analysis had valid numeric LOS and resource counts.

| Indicator | Formula / definition | Result type and units |
| --- | --- | --- |
| Total encounters | Count distinct encounter IDs in the selected cohort. | Discrete quantitative / encounters |
| Unique patients | Count distinct patient IDs in the selected cohort. | Discrete quantitative / patients |
| Encounters per patient | Total encounters / unique patients. | Continuous quantitative ratio / encounters per patient |
| Total hospital days | Sum of LOS across encounters. | Discrete quantitative / hospital days |
| Mean LOS | Total hospital days / number of valid encounters. | Continuous quantitative / days per encounter |
| Median LOS | 50th percentile of observed LOS (middle of the ordered distribution). | Quantitative / days |
| Mode LOS | Most frequent observed stay duration. | Discrete quantitative / days |
| Standard deviation of LOS | Sample standard deviation of LOS around its mean. | Continuous quantitative / days |
| Mean resource count | Total resource count / number of encounters. | Continuous quantitative / procedures or distinct medications per encounter |
| Cumulative resource count | Sum of resource counts across encounters. | Discrete quantitative / summed counts |
| Cumulative resource share | Group resource count / overall corresponding resource count × 100. | Continuous quantitative / % |
| Procedure intensity | Group total procedures / group total hospital days. | Continuous quantitative ratio / procedures per hospital day |
| Early readmission count | Sum of binary early-readmission flags among eligible encounters. | Discrete quantitative / eligible encounters labeled early readmission |
| Early readmission proportion | Early readmission count / number of eligible encounters × 100. | Continuous quantitative proportion / % |
| 95% confidence interval | Estimate ± 1.96 × approximate patient-clustered standard error (see Section 8). | Interval / same units as estimate |

#### Length of stay (LOS)

LOS is the number of hospital days for an encounter, not the number of visits. The total expresses cumulative demand; the mean describes the duration of a typical encounter in the arithmetic sense.

$$
\text{Total hospital days}_G = \sum_{i\in G} L_i
$$

$$
\text{Mean LOS}_G = \frac{\sum_{i\in G} L_i}{n_G}
$$

**Actual example:** for ages 70–79, 119,675 hospital days divided by 26,068 encounters gives 4.59 days per encounter. This group accounts for 26.75% of all 447,362 recorded hospital days.

The sample standard deviation, used to describe variability of individual stays, is:

$$
s_L=\sqrt{\frac{\sum_{i\in G}(L_i-\overline L_G)^2}{n_G-1}}
$$

This is not the standard error of the mean or a measure of bed occupancy.

#### Inpatient resource utilization and intensity

Inpatient resource utilization describes the quantities of services or medications recorded during the current stay. The selected resource count can be laboratory procedures, non-laboratory procedures or distinct medications.

$$
\text{Mean resource use}_G = \frac{\sum_{i\in G}R_i}{n_G}
$$

$$
\text{Resource share}_G(\%)=100\times\frac{\sum_{i\in G}R_i}{\sum_{i\in A}R_i}
$$

Here $A$ denotes the entire analysis cohort. Resource share answers how much of the recorded total is concentrated in a group.

$$
\text{Procedure intensity}_G=\frac{\sum_{i\in G}R_i}{\sum_{i\in G}L_i}
$$

The group intensity is a **ratio of sums**, not the unweighted mean of individual encounter ratios. For example, two hypothetical encounters with 30 procedures in 2 days and 60 procedures in 10 days have individual intensities of 15 and 6 procedures/day. Their aggregate intensity is 90/12 = 7.5 procedures/day, rather than (15 + 6)/2 = 10.5.

**Actual example:** ages 0–9 had 6,603 laboratory procedures over 410 hospital days, giving 16.10 laboratory procedures per hospital day. This does not reveal the timing of procedures. Medication counts are not divided by days in the intensity analysis because they count distinct medications over the stay rather than doses or daily administrations.

#### Inpatient history and recorded early readmission

Inpatient history is a prior-year explanatory variable. Early readmission is a subsequent encounter outcome. The early-readmission flag is:

$$
Y_i=\begin{cases}
1 & \text{if the encounter is labeled early readmission}\\
0 & \text{if the encounter is labeled later or no recorded readmission}
\end{cases}
$$

An encounter is eligible under the primary exploratory definition if its discharge disposition is not in the specified death/hospice codes (11, 13, 14, 19, 20). Thus:

$$
\text{Early readmission proportion}_G(\%)=
100\times\frac{\sum_{i\in E_G}Y_i}{|E_G|}
$$

- **Numerator:** eligible encounters with `readmitted == "<30"`.
- **Denominator:** all eligible encounters, including those labeled `NO` and `>30`.
- **Unit:** percentage of eligible encounters, **not unique patients**.
- **Example:** 11,314 / 99,343 × 100 = 11.39%.

For the 5+ prior inpatient visits group, 731 / 1,969 × 100 = 37.13%; for the zero-prior-inpatient-visits group, 5,690 / 66,245 × 100 = 8.59%. These results compare recorded early outcomes by prior inpatient history. They are descriptive proportions, not risk-adjusted or validated unplanned 30-day readmission rates.

#### Stratified analysis and group size

For the age-by-admission-type heatmaps, each cell represents a subset defined by **both** categorical variables. The mean LOS or readmission proportion is recalculated within that subset using the formulas above.

The label `n < 30` means fewer than 30 encounters contribute to that particular cell. It is a chosen presentation threshold to flag small groups, not a requirement for computing a mean; no records are deleted. In the LOS heatmap, ages 0–9 had 105 emergency, 16 elective and 25 urgent encounters. The latter two cells are masked in the plot, while the underlying means and counts remain in the report tables.


<hr />

## 3. Length of stay analysis

### 3.1 Distribution of hospital stay

<p align="center">
  <a href="reports/figures/01_los_distribution.png"><img src="reports/figures/01_los_distribution.png" alt="Distribution of hospital stay" width="850" /></a>
  <br /><sub>Distribution of hospital stay · Click to open full resolution</sub>
</p>

The distribution was right-skewed, with a mode of 3 days, median of 4 days and mean of 4.40 days. In total, 63,112 encounters (62.02%) lasted 1–4 days. The frequency declined substantially for longer stays. Interpretation is conditional on the dataset's 1–14 day inclusion window.

### 3.2 Age and cumulative hospital days

<p align="center">
  <a href="reports/figures/02_los_by_age.png"><img src="reports/figures/02_los_by_age.png" alt="Average length of stay and total days by age" width="850" /></a>
  <br /><sub>Average length of stay and total days by age · Click to open full resolution</sub>
</p>

Mean LOS generally increased across age groups, from 2.55 days among children aged 0–9 to 4.81 days among adults aged 80–89, before declining slightly to 4.76 days in the oldest group.

| Age group | Encounters | Mean LOS (days) | Total hospital days |
| --- | ---: | ---: | ---: |
| 0–9 | 161 | 2.55 | 410 |
| 60–69 | 22,483 | 4.38 | 98,526 |
| 70–79 | 26,068 | 4.59 | 119,675 |
| 80–89 | 17,197 | 4.81 | 82,694 |
| 90–99 | 2,793 | 4.76 | 13,283 |

Adults aged 70–79 accounted for 26.75% of all hospital days, and adults aged 60–89 accounted for 67.26%. The group with the longest average stay is not the group with the greatest cumulative bed-day demand proxy. This difference matters for capacity planning.

## 4. Inpatient resource utilization

### 4.1 Average resource utilization by age

<p align="center">
  <a href="reports/figures/03_resources_by_age.png"><img src="reports/figures/03_resources_by_age.png" alt="Laboratory, non-laboratory and medication counts by age" width="850" /></a>
  <br /><sub>Laboratory, non-laboratory and medication counts by age · Click to open full resolution</sub>
</p>

Laboratory procedure counts remained relatively stable across age groups (41.01–44.70 per encounter). Non-laboratory procedures and distinct medications peaked at ages 60–69 (1.57 and 17.15 per encounter, respectively) and declined in older groups. Longer stays at older ages do not necessarily correspond to higher utilization of every resource.

### 4.2 Resource utilization by length of stay

<p align="center">
  <a href="reports/figures/04_resources_by_los.png"><img src="reports/figures/04_resources_by_los.png" alt="Average resource counts by hospital stay duration" width="850" /></a>
  <br /><sub>Average resource counts by hospital stay duration · Click to open full resolution</sub>
</p>

| Resource per encounter | 1-day stay | 14-day stay |
| --- | ---: | ---: |
| Laboratory procedures | 32.92 | 55.59 |
| Non-laboratory procedures | 1.25 | 2.41 |
| Distinct medications | 11.09 | 25.57 |

Longer encounters generally accumulated more resources. Laboratory counts increased more slowly at longer stays and were nearly unchanged between days 13 and 14. Non-laboratory counts initially fell from day 1 to day 2 before increasing. These cross-sectional comparisons do not describe the timing of individual procedures or prove that LOS causes resource use.

### 4.3 Resource intensity

<p align="center">
  <a href="reports/figures/05_resource_intensity.png"><img src="reports/figures/05_resource_intensity.png" alt="Laboratory and non-laboratory procedure intensity by age" width="850" /></a>
  <br /><sub>Laboratory and non-laboratory procedure intensity by age · Click to open full resolution</sub>
</p>

Laboratory procedure intensity generally decreased with age: 16.10 procedures per hospital day for ages 0–9, 10.59 for ages 40–49 and 9.17 for ages 80–89. The youngest group contained only 161 encounters, so its estimate should be interpreted cautiously. Non-laboratory procedure intensity peaked at ages 50–59 (0.38 per day). Total resource volume and resource intensity capture different operational dimensions.

### 4.4 Cumulative resource demand

<p align="center">
  <a href="reports/figures/06_cumulative_resource_share.png"><img src="reports/figures/06_cumulative_resource_share.png" alt="Share of total resources by age" width="850" /></a>
  <br /><sub>Share of total resources by age · Click to open full resolution</sub>
</p>

The 70–79 age group had the largest cumulative counts across all three resource measures.

| Resource | Count at ages 70–79 | Share of cohort total |
| --- | ---: | ---: |
| Laboratory procedures | 1,125,027 | 25.65% |
| Non-laboratory procedures | 35,919 | 26.35% |
| Sum of distinct-medication counts | 427,719 | 26.23% |

The concentration of total demand differs from the pattern of per-encounter and per-day averages. These counts are proxies for service volume, not costs or staffing requirements.

## 5. Recorded early readmission analysis

### 5.1 Cohort eligibility and outcome distribution

The primary definition excludes discharge disposition IDs 11, 13, 14, 19 and 20 (documented deaths or hospice dispositions). These 2,423 excluded encounters remain in the general LOS and resource analysis. The exploratory primary cohort retains transfers and unknown discharge dispositions; the effect of alternative eligibility definitions is shown below.

<p align="center">
  <a href="reports/figures/07_readmission_distribution.png"><img src="reports/figures/07_readmission_distribution.png" alt="Readmission outcome distribution" width="850" /></a>
  <br /><sub>Readmission outcome distribution · Click to open full resolution</sub>
</p>

| Recorded category | Eligible encounters |
| --- | ---: |
| No recorded readmission (`NO`) | 52,527 |
| Later readmission (`>30`) | 35,502 |
| Early readmission (`<30`) | 11,314 |
| **Total eligible** | **99,343** |

The recorded early readmission proportion was **11.39%**. Both `NO` and `>30` belong in the denominator as encounters without a recorded early readmission. The indicator is not a validated, risk-adjusted or necessarily unplanned readmission metric, and complete follow-up cannot be verified.

### 5.2 Age and early readmission

<p align="center">
  <a href="reports/figures/08_readmission_by_age.png"><img src="reports/figures/08_readmission_by_age.png" alt="Early readmission proportion and event count by age" width="850" /></a>
  <br /><sub>Early readmission proportion and event count by age · Click to open full resolution</sub>
</p>

Early readmission did not increase monotonically with age. The highest observed age-specific proportion was 14.31% for ages 20–29 (236/1,649), compared with 12.57% for ages 80–89 (2,065/16,434). However, the former estimate was less precise. The 70–79 group had the largest number of early readmissions (3,054; 12.06% of eligible encounters in that age group). Thus, a high proportion and a high absolute count identify different priorities.

### 5.3 Length of stay and early readmission

<p align="center">
  <a href="reports/figures/09_readmission_by_los.png"><img src="reports/figures/09_readmission_by_los.png" alt="Early readmission by hospital stay duration" width="850" /></a>
  <br /><sub>Early readmission by hospital stay duration · Click to open full resolution</sub>
</p>

The observed proportion increased from 8.39% for one-day stays to 14.81% for ten-day stays. It fluctuated at longer durations, including a decline to 10.85% for eleven-day stays. Longer stays may reflect differences in severity or care complexity; these associations do not establish that changing LOS would affect readmission.

### 5.4 Previous inpatient visits

<p align="center">
  <a href="reports/figures/10_readmission_by_history.png"><img src="reports/figures/10_readmission_by_history.png" alt="Early readmission and encounter volume by previous inpatient visits" width="850" /></a>
  <br /><sub>Early readmission and encounter volume by previous inpatient visits · Click to open full resolution</sub>
</p>

| Previous inpatient visits (prior year) | Eligible encounters | Early readmissions | Proportion | Patient-clustered 95% CI |
| --- | ---: | ---: | ---: | --- |
| 0 | 66,245 | 5,690 | 8.59% | 8.38–8.80% |
| 1 | 18,984 | 2,516 | 13.25% | 12.77–13.74% |
| 2 | 7,300 | 1,309 | 17.93% | 17.05–18.81% |
| 3–4 | 4,845 | 1,068 | 22.04% | 20.84–23.25% |
| 5+ | 1,969 | 731 | 37.13% | 34.54–39.71% |

A clear descriptive gradient was observed with previous inpatient utilization. The proportion in the 5+ group was approximately 4.32 times that in the zero-prior-visit group, a difference of 28.54 percentage points. The zero-prior-visit group nevertheless accounted for the largest absolute number of early readmissions. This suggests that any future review should consider both high-proportion groups and high-volume groups.

### 5.5 Sensitivity to readmission eligibility

<p align="center">
  <a href="reports/figures/11_readmission_sensitivity.png"><img src="reports/figures/11_readmission_sensitivity.png" alt="Sensitivity of recorded early readmission rates to eligibility rules" width="850" /></a>
  <br /><sub>Sensitivity of recorded early readmission rates to eligibility rules · Click to open full resolution</sub>
</p>

| Cohort definition | Encounters | Early readmissions | Proportion |
| --- | ---: | ---: | ---: |
| All encounters (reference only) | 101,766 | 11,357 | 11.16% |
| Exclude death codes only | 100,114 | 11,357 | 11.34% |
| Primary: exclude death/hospice codes | 99,343 | 11,314 | 11.39% |
| Primary + exclude unknown discharge dispositions | 94,663 | 10,763 | 11.37% |
| Primary restricted to home/home health (IDs 1 and 6) | 73,136 | 7,240 | 9.90% |

The primary estimate was similar after excluding unknown dispositions. The narrower home/home-health cohort had a lower proportion, illustrating how cohort composition affects the indicator rather than establishing an effect of discharge destination.

<hr />

## 6. Administrative and clinical comparisons

### 6.1 Admission type

<p align="center">
  <a href="reports/figures/12_admission_type.png"><img src="reports/figures/12_admission_type.png" alt="Mean LOS and resource utilization by admission type" width="850" /></a>
  <br /><sub>Mean LOS and resource utilization by admission type · Click to open full resolution</sub>
</p>

| Admission type | Encounters | Mean LOS | Total days | Mean lab | Mean non-lab | Mean medications |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Emergency | 53,990 | 4.38 | 236,383 | 47.25 | 1.02 | 15.39 |
| Elective | 18,869 | 4.32 | 81,523 | 34.97 | 2.08 | 18.63 |
| Urgent | 18,480 | 4.61 | 85,206 | 40.86 | 1.54 | 15.08 |
| Unknown | 10,396 | 4.24 | 44,116 | 40.26 | 1.30 | 16.27 |

Emergency admissions accumulated 52.84% of all hospital days. Urgent admissions had the longest mean LOS among the three main types. Emergency admissions had higher mean laboratory utilization, whereas elective encounters had higher mean non-laboratory procedures and medication counts. The trauma-center and newborn groups had only 21 and 10 encounters, respectively; their estimates are not suitable for broad comparison.

### 6.2 Primary diagnosis codes

<p align="center">
  <a href="reports/figures/13_primary_diagnosis.png"><img src="reports/figures/13_primary_diagnosis.png" alt="Average LOS and resource utilization by primary diagnosis code" width="850" /></a>
  <br /><sub>Average LOS and resource utilization by primary diagnosis code · Click to open full resolution</sub>
</p>

The 12 most frequent original primary diagnosis codes were compared separately; all other known codes were pooled into a heterogeneous group and unknown diagnoses were preserved separately. No numerical operations were applied to the codes.

Among the 12 displayed individual codes, code `486` had the longest average stay (5.04 days across 3,508 encounters), code `410` had the highest mean laboratory count (48.05), code `414` had the highest mean non-laboratory procedure count (3.87), and code `715` had the highest mean distinct-medication count (21.72). Code `786` had the shortest mean stay (2.12 days). These patterns show that different clinical categories may generate different resource profiles. Code-level results are reported without assigning clinical names, pending a verified ICD-9-CM dictionary. The pooled category should not be interpreted as a single diagnosis.

## 7. Stratified descriptive analysis

### 7.1 Age × admission type: LOS

<p align="center">
  <a href="reports/figures/14_los_age_admission.png"><img src="reports/figures/14_los_age_admission.png" alt="Heatmap of length of stay by age and admission type" width="850" /></a>
  <br /><sub>Heatmap of length of stay by age and admission type · Click to open full resolution</sub>
</p>

The general age-related increase in LOS persisted within emergency, elective and urgent admissions, although it was not uniformly monotonic. For example, urgent admissions had mean LOS of 4.36 days at ages 50–59 and 4.98 days at ages 80–89; elective admissions increased from 4.08 to 5.05 days in the same age groups.

### 7.2 Age × admission type: early readmission

<p align="center">
  <a href="reports/figures/15_readmission_age_admission.png"><img src="reports/figures/15_readmission_age_admission.png" alt="Heatmap of early readmission by age and admission type" width="850" /></a>
  <br /><sub>Heatmap of early readmission by age and admission type · Click to open full resolution</sub>
</p>

Readmission patterns varied across admission types. At ages 20–29, the observed proportions were 15.49% for emergency, 7.67% for elective and 17.25% for urgent encounters (936, 287 and 284 eligible encounters). At ages 70–79 the corresponding proportions were 12.80%, 10.76% and 11.86%. This emphasizes the value of comparing admissions within age groups rather than relying solely on marginal averages.

Cells with fewer than 30 encounters are masked in the heatmaps. The threshold is a pragmatic display rule, not a significance criterion. Stratification is descriptive; it does not control for all potential confounders.

## 8. Statistical uncertainty

<p align="center">
  <a href="reports/figures/16_clustered_confidence_intervals.png"><img src="reports/figures/16_clustered_confidence_intervals.png" alt="Patient-clustered 95 percent confidence intervals" width="850" /></a>
  <br /><sub>Patient-clustered 95 percent confidence intervals · Click to open full resolution</sub>
</p>

Because some patients had multiple hospital encounters, approximate 95% confidence intervals were calculated using patient-clustered standard errors. Estimates remain encounter-weighted, but observations from the same patient are not treated as independent. Groups with fewer than 30 patient clusters receive no interval; intervals for proportions are bounded to 0–100%.

### 8.1 How to read and calculate the intervals

The dot in each graph is the observed mean LOS or the observed early readmission proportion. The vertical line shows its approximate 95% confidence interval; a longer line indicates a less precise estimate. The interval is not a range containing 95% of individual hospitalizations. Under the assumptions of the method, approximately 95% of intervals constructed over repetitions of the sampling procedure would contain the target population parameter.

If observations were independent, an introductory expression for the mean standard error would be $SE=s/\sqrt{n}$. However, a patient can have multiple encounters, so the notebook uses a patient-clustered standard error instead. For a selected group, let $X_i$ be the outcome (LOS in days or the binary early readmission flag), $n$ the number of encounters and $K$ the number of distinct patients. For each patient $j$, let $m_j$ count their encounters and $S_j$ be the sum of their outcomes.

$$
\hat\mu = \frac{\sum_{j=1}^{K}S_j}{n},
\qquad n=\sum_{j=1}^{K}m_j
$$

$$
u_j=S_j-m_j\hat\mu
$$

$$
SE_{\mathrm{cluster}}=\frac{1}{n}\sqrt{\frac{K}{K-1}\sum_{j=1}^{K}u_j^2}
$$

$$
CI_{95\%}\approx\left[\hat\mu-1.96SE_{\mathrm{cluster}},\;\hat\mu+1.96SE_{\mathrm{cluster}}\right]
$$

For the binary outcome, the resulting proportion and bounds are converted to percentages; bounds are clipped to 0–100%. The estimate itself does not change when using clustered standard errors: only its uncertainty calculation changes. The notebook uses an approximate normal interval, assumes distinct patient clusters are independent, and suppresses intervals for fewer than 30 patient clusters. That cutoff is separate from the heatmap's 30-encounter display rule. These approximate intervals can be less reliable for very small groups or rare outcomes, even after clipping.

For example, a patient with three LOS observations of 3, 4 and 5 days contributes three encounters to the mean but one patient cluster to its uncertainty. This reflects possible dependence among the encounters of the same person without treating each patient as equally weighted in the point estimate.

### 8.2 Examples from the actual analysis

| Estimate | Value | Approximate 95% CI |
| --- | ---: | --- |
| Mean LOS, ages 0–9 | 2.55 days | 2.35–2.75 |
| Mean LOS, ages 80–89 | 4.81 days | 4.76–4.86 |
| Early readmission, ages 20–29 | 14.31% | 10.74–17.88% |
| Early readmission, ages 80–89 | 12.57% | 12.03–13.10% |
| Overall recorded early readmission | 11.39% | 11.15–11.62% |

The relatively wide interval among ages 20–29 illustrates why point estimates alone should not be used to rank age groups. These are approximate descriptive intervals, not formal evidence of causality or hospital-level representativeness. No formal multiple-comparison testing was performed.

## 9. Conclusions and potential operational implications

- **Capacity review:** distinguish high-LOS groups from high-volume groups. The largest share of cumulative hospital days occurred among adults aged 70–79, not among those with the longest mean stay.
- **Resource planning:** consider resource-specific quantities and intensity rather than relying exclusively on LOS. Procedure and medication utilization differ by admission type, age and diagnosis code.
- **Readmission review:** previous inpatient visits identify a useful stratification variable for further quality-of-care investigation. A high observed proportion does not automatically identify a preventable readmission, and high-volume groups may contribute more recorded events.
- **Data governance:** publish explicit cohort definitions, distinguish counts from proportions, and include group sizes and uncertainty. Sensitivity analysis should accompany readmission indicators.

These findings can guide the design of an operational dashboard and suggest questions for more detailed investigation. They do not justify clinical interventions or staffing decisions without current, local hospital data.

### Limitations

- The dataset spans 1999–2008, covers a selected population involving diabetes, and is restricted to LOS of 1–14 days.
- Hospital IDs, encounter dates, bed capacity, costs, discharge follow-up and procedure timing are unavailable; actual occupancy, temporal trends, healthcare costs and complete 30-day tracking cannot be determined.
- Diagnosis, disease severity, comorbidities, socioeconomic circumstances and treatment differences may confound associations.
- Administrative discharge codes include transfers and unknown dispositions; even with sensitivity analysis, the outcome is a recorded early readmission category, not a standardized readmission quality measure.
- Patient-clustered intervals account for repeated encounters within patients but not hospital-level clustering; hospital IDs are absent.
- Results describe encounters, not unique-patient risk. Small groups, especially pediatric and rare admission groups, need cautious interpretation.
- All comparisons are observational and descriptive; no prediction, causal inference or risk adjustment was attempted.

<hr />

## 10. Power BI dashboard

The Power BI report uses the PostgreSQL analytics view in Import mode. Report pages present the same analytical themes as the notebook, with slicers allowing comparison across selected subgroups. The following are **actual screenshots of the local report**, not fabricated mockups. The three screenshots show the redesigned report with the full dataset selected; the overview and readmission KPI cards match the global reference totals.

### 10.1 Hospital overview

<p align="center">
  <a href="reports/dashboard/01_hospital_overview.png"><img src="reports/dashboard/01_hospital_overview.png" alt="Hospital overview — full cohort" width="920" /></a>
  <br /><sub>Hospital overview — full cohort · Click to open full resolution</sub>
</p>

The report displays total encounters, distinct patients, mean length of stay and total hospital days, as well as LOS and cumulative hospital days by age group. The four displayed global KPIs are 101,766 encounters, 71,518 patients, 4.40 days mean LOS and 447,362 total hospital days, consistent with the Python EDA.

### 10.2 Readmission analysis

<p align="center">
  <a href="reports/dashboard/02_readmissions.png"><img src="reports/dashboard/02_readmissions.png" alt="Readmissions — full eligible cohort" width="920" /></a>
  <br /><sub>Readmissions — full eligible cohort · Click to open full resolution</sub>
</p>

The report displays eligible encounters, recorded early readmissions and their proportion by age, stay duration and prior-year inpatient history. The dashboard shows 99,343 eligible encounters, 11,314 early readmissions and 11.39% recorded early readmission, matching the reference analysis. The duplicate LOS plot was removed and the measure is displayed as a percentage.

### 10.3 Inpatient resource utilization

<p align="center">
  <a href="reports/dashboard/03_resource_utilization.png"><img src="reports/dashboard/03_resource_utilization.png" alt="Resource utilization — laboratory procedures, non-laboratory procedures and distinct medications" width="920" /></a>
  <br /><sub>Resource utilization — laboratory procedures, non-laboratory procedures and distinct medications · Click to open full resolution</sub>
</p>

The report compares mean laboratory procedures, non-laboratory procedures and distinct medications by age, and mean laboratory procedures and distinct medications by LOS. Gender and admission-type slicers support subgroup comparisons. The lower-right chart displays laboratory procedure intensity by age; the intended measure is total laboratory procedures divided by total hospital days (Section 2.3), rather than a sum of encounter-level ratios.

### 10.4 Measure definitions and dashboard QA

<details>
<summary><strong>Expand DAX measure definitions</strong></summary>

The intended filter-aware Power BI measures are equivalent to the following DAX (table name assumed to be `Encounters`; substitute the actual imported name if needed). Create each as a separate measure. These examples are reference definitions; the supplied screenshots do not establish the underlying DAX implementation.

```dax
Total Encounters = DISTINCTCOUNT(Encounters[encounter_id])
```

```dax
Unique Patients = DISTINCTCOUNT(Encounters[patient_nbr])
```

```dax
Total Hospital Days = SUM(Encounters[time_in_hospital])
```

```dax
Average LOS = DIVIDE([Total Hospital Days], [Total Encounters])
```

```dax
Eligible Encounters =
CALCULATE(
    [Total Encounters],
    KEEPFILTERS(NOT (Encounters[discharge_disposition_id] IN {"11", "13", "14", "19", "20"}))
)
```

```dax
Early Readmissions =
CALCULATE(
    [Eligible Encounters],
    KEEPFILTERS(Encounters[readmitted_30d] = 1)
)
```

```dax
Readmission Rate = DIVIDE([Early Readmissions], [Eligible Encounters])
```

```dax
Lab Procedures per Hospital Day =
DIVIDE(SUM(Encounters[num_lab_procedures]), [Total Hospital Days])
```

The ID fields are stored as text in PostgreSQL. If Power Query converted the discharge ID column to a whole number, use numeric literals instead of strings in the eligibility measure. Format Readmission Rate as Percentage (do not multiply the DAX result by 100). Use the corresponding averages for laboratory, non-laboratory and distinct-medication counts.

</details>

**Dashboard verification:** the supplied screenshots show the global overview and readmission KPIs consistent with the Python reference values. The rate is formatted as a percentage, the duplicate LOS plot has been removed, and the six-panel resource dashboard includes the intended intensity indicator. Some categorical charts remain sorted by metric magnitude rather than chronological age or prior-visit count; chronological sorting is an optional presentation improvement. The Power BI application locale still supplies some Spanish built-in labels. The PBIX file was not supplied for independent inspection of the underlying DAX or filter interactions.

<hr />

## 11. Reproduction guide

### Repository layout

```text
healthcare-diabetes-analytics/
├── README.md
├── ETL_README.md
├── .env.example
├── .gitignore
├── .dockerignore
├── compose.yaml
├── Dockerfile
├── requirements.txt
├── requirements-etl.txt
├── data/
│   ├── raw/                 # diabetic_data.csv, IDS_mapping.csv (local)
│   └── processed/           # encounters_clean.csv (generated)
├── notebooks/               # data inspection, cleaning, EDA
├── pipeline/                # extract, transform, validate, load, main
├── sql/                     # schema, view, population and verification
├── tests/                   # synthetic transformation tests
└── reports/
    ├── architecture/system_architecture.png
    ├── dashboard/           # screenshot PNGs
    ├── figures/             # 16 EDA figures
    └── EDA_Figures_and_Tables.pdf
```

### 11.1 Download and configure

1. Download the dataset from its [official UCI page](https://archive.ics.uci.edu/dataset/296/diabetes+130-us+hospitals+for+years+1999-2008). Extract `diabetic_data.csv` and `IDS_mapping.csv` into `data/raw/`.
2. Install Docker Desktop (or Docker Engine with Compose). Use the existing project configuration files and run commands from the repository root.
3. Create a local `.env` from the example and set a password. On Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Do not overwrite an existing `.env` if PostgreSQL has already been initialized; keep the original valid database password. Never commit the real `.env`, raw or processed encounter data, or local virtual environment.

### 11.2 Execute the ETL and verify PostgreSQL

```powershell
docker compose up -d db
docker compose run --rm --build etl
```

The ETL image requires network access to download dependencies when first built. Expected successful reference log:

```text
SUCCESS encounters=101766 patients=71518 days=447362 eligible=99343 early=11314
```

Verify from the project root:

```powershell
Get-Content .\sql\04_verify.sql -Raw | docker compose exec -T db psql -v ON_ERROR_STOP=1 -U healthcare -d healthcare
```

Repeat `docker compose run --rm etl` to check that the same source produces unchanged counts rather than duplicating records. This is a full refresh replacing the contents of the six project tables; back up manual changes first. Do not use `docker compose down -v` unless you intend to delete the database volume.

Optional unit tests (simulated inputs):

```powershell
docker compose run --rm --build etl python -m unittest discover -s tests -v
```

See [ETL implementation and operational notes](ETL_README.md) for implementation details. The expected figures are from the established EDA; this documentation package does not include a fresh Docker execution log. Dependency versions are bounded but not fully locked.

### 11.3 Reproduce the statistical analysis

Create a virtual environment, install the project dependencies and open the notebooks in the `notebooks/` directory:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

The automated ETL already generates `data/processed/encounters_clean.csv`. Alternatively, run the existing data inspection and cleaning notebooks before the exploratory notebook. Run `03_exploratory_analysis_complete.ipynb` (or the equivalent filename in the repository) from the notebooks directory so relative paths resolve correctly. Its export cells regenerate the 16 EDA images and PDF in `reports/`. The documentation package includes the figures exported from the actual analysis report, not from the Power BI screenshots.

[Full EDA figures and tables (PDF)](reports/EDA_Figures_and_Tables.pdf)

### 11.4 Connect Power BI Desktop

- Select **PostgreSQL database** in Get Data.
- Server: `localhost:5433`; database: `healthcare`; user: `healthcare`; password: the local configured value.
- Select `analytics.v_encounters` in Import mode.
- Open the existing report or reproduce the measures and visuals described above; use Refresh to import updated data.

### 11.5 Portfolio and future work

Publish code, notebooks, documentation and aggregate figures; review notebook outputs and PBIX contents before public release because they can contain encounter-level records or embedded data. Do not commit credentials or local database files. The source is a public dataset, but publishing a full copy is unnecessary for reproducibility.

The local architecture separates batch processing, data storage and reporting so components can later migrate independently to managed cloud storage, batch compute and a hosted PostgreSQL database. Cloud deployment and scheduling are future work, not current project capabilities.


## References and attribution

- [UCI Machine Learning Repository: Diabetes 130-US Hospitals for Years 1999–2008](https://doi.org/10.24432/C5230J). Dataset distributed under CC BY 4.0.
- Strack, B., DeShazo, J. P., Gennings, C., et al. (2014). *Impact of HbA1c Measurement on Hospital Readmission Rates: Analysis of 70,000 Clinical Database Patient Records*. BioMed Research International. [https://doi.org/10.1155/2014/781670](https://doi.org/10.1155/2014/781670).

The analyses and figures are original descriptive computations from the public dataset; they are not results reported by the original paper.

<p align="center"><a href="#executive-summary">Back to overview &uarr;</a> &nbsp;&middot;&nbsp; <a href="#11-reproduction-guide">Reproduce the analysis</a></p>
