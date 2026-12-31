<h1 align="center">Automated ETL — Healthcare Diabetes Analytics</h1>

<p align="center"><strong>Batch processing &bull; Validated data &bull; Relational storage</strong></p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3776AB?style=flat-square&amp;logo=python&amp;logoColor=white" />
  <img alt="Pandas" src="https://img.shields.io/badge/Pandas-150458?style=flat-square&amp;logo=pandas&amp;logoColor=white" />
  <img alt="Docker Compose" src="https://img.shields.io/badge/Docker%20Compose-2496ED?style=flat-square&amp;logo=docker&amp;logoColor=white" />
  <img alt="PostgreSQL 16" src="https://img.shields.io/badge/PostgreSQL-16-4169E1?style=flat-square&amp;logo=postgresql&amp;logoColor=white" />
  <img alt="Power BI" src="https://img.shields.io/badge/Power%20BI-F2C811?style=flat-square" />
  <img alt="Batch full refresh" src="https://img.shields.io/badge/ETL-Batch%20full%20refresh-087F79?style=flat-square" />
</p>

<p align="center">
  <a href="README.md">Main project</a> &nbsp;&middot;&nbsp;
  <a href="#architecture">Architecture</a> &nbsp;&middot;&nbsp;
  <a href="#merge-into-the-existing-project">Setup</a> &nbsp;&middot;&nbsp;
  <a href="#run-from-powershell">Run</a> &nbsp;&middot;&nbsp;
  <a href="#verify-idempotency">Verify</a> &nbsp;&middot;&nbsp;
  <a href="#optional-transformation-tests">Tests</a>
</p>

<hr />

## Purpose

Run the same validated processing and relational database load from a single command. This is a **batch full-refresh pipeline for the fixed historical UCI dataset**, not a live or incremental ingestion system.

## Architecture

<p align="center">
  <a href="reports/architecture/system_architecture.png"><img src="reports/architecture/system_architecture.png" alt="Local end-to-end system architecture" width="920" /></a>
  <br /><sub>System architecture — open full resolution</sub>
</p>

<table width="100%">
  <tr>
    <td width="25%" align="center"><sub>01</sub><br /><strong>EXTRACT</strong><br /><sub>Raw CSV + mapping</sub></td>
    <td width="25%" align="center"><sub>02</sub><br /><strong>TRANSFORM</strong><br /><sub>Clean + derive fields</sub></td>
    <td width="25%" align="center"><sub>03</sub><br /><strong>VALIDATE</strong><br /><sub>Integrity + baseline</sub></td>
    <td width="25%" align="center"><sub>04</sub><br /><strong>LOAD</strong><br /><sub>Transactional SQL</sub></td>
  </tr>
</table>

<details>
<summary><strong>Expand logical data-flow diagram (Mermaid)</strong></summary>

```mermaid
flowchart LR
    A[Raw CSV + IDS mapping] --> B[ETL container: Python]
    B --> C[Extract]
    C --> D[Transform]
    D --> E[Validate]
    E --> F[PostgreSQL container: db]
    F --> G[Staging schema]
    G --> H[Analytics: five related tables]
    H --> I[analytics.v_encounters]
    I --> J[Power BI Desktop: Import]
    F --- K[(Existing postgres_data volume)]
    B --> L[Processed CSV]
```

</details>

The PostgreSQL container exposes port 5432 internally and 5433 on the Windows host. The ETL container connects via Docker's service name `db:5432`, not `localhost:5433`. Power BI continues to connect to `localhost:5433`. No API is needed.

- `extract.py`: reads the original dataset and the three mapping dictionaries.
- `transform.py`: reproduces the 28-column transformation in the supplied cleaning notebook.
- `validate.py`: checks required fields, duplicates, ranges, mappings and the fixed dataset baseline.
- `load.py`: connects using environment variables, imports data via PostgreSQL COPY, reloads the normalized tables and verifies the view.
- `main.py`: orchestrates all four steps and logs their status.
- `sql/`: schema, view, population and verification statements.
- `Dockerfile`: defines a Python image containing the pipeline and its dependencies.
- `compose.yaml`: defines the existing PostgreSQL service and the new ETL service; the ETL profile runs only when explicitly requested.

<table width="100%">
  <tr><th align="left">ETL container</th><th align="left">PostgreSQL container</th></tr>
  <tr><td>Transient batch job<br />Runs on demand and exits<br />Connects to <code>db:5432</code></td><td>Persistent database service<br />Receives SQL queries<br />Host port <code>localhost:5433</code></td></tr>
  <tr><td>Processed CSV saved on host</td><td>State saved in <code>postgres_data</code> volume</td></tr>
</table>

<hr />

## Merge into the existing project

Extract this package **inside** the existing project directory, preserving the raw CSVs, notebooks, Power BI report, previous README and existing `.env`. Review/replace only the old `compose.yaml` and add the new files. Keep `.env` and the data directories out of Git; the Docker build context excludes them.

Expected inputs:

- `data/raw/diabetic_data.csv`
- `data/raw/IDS_mapping.csv`
- Existing local `.env` with `POSTGRES_PASSWORD` set (the same password PostgreSQL was initialized with).

> [!IMPORTANT]
> The existing `postgres_data` volume name, database, container, user and host port are preserved **when run from the same Compose project directory**. Do not run `docker compose down -v`. This pipeline replaces the contents of the six project-owned tables with the validated source dataset. Back up any manual changes to these tables before running. It does not delete other databases, tables or volumes.

## Run from PowerShell

From the project root, with Docker Desktop running:

```powershell
docker compose up -d db
docker compose run --rm --build etl
```

The second command builds the ETL image, starts a temporary container, waits for the database dependency to be healthy, executes the pipeline and removes the ETL container on exit. The PostgreSQL container remains running. The image build requires access to Docker Hub and PyPI. Subsequent runs can omit `--build` if the code and dependencies have not changed.

Expected final log (values from the prior validated EDA, not a new execution):

```text
SUCCESS encounters=101766 patients=71518 days=447362 eligible=99343 early=11314
```

The original raw files are mounted read-only. The pipeline writes a temporary processed CSV, validates its data, and refreshes staging + all five analytics tables in **one PostgreSQL transaction**. A failed SQL operation or KPI check rolls back the database transaction. Foreign-key checks remain active. The existing view name, columns and types are preserved so the Power BI connection need not change. The processed CSV is atomically replaced after the transaction commits; the filesystem and database are not a single distributed transaction, so rerun if the final CSV rename fails. Concurrent pipeline runs are not recommended.

The baseline check deliberately rejects a different dataset or an incomplete input. Existing staging or encounter counts other than zero and 101,766 are also rejected before the refresh. This is not a general-purpose update process for an operational database.

<hr />

## Verify idempotency

<table width="100%">
  <tr>
    <td align="center" width="33%"><sub>ENCOUNTERS</sub><br /><strong>101,766</strong></td>
    <td align="center" width="33%"><sub>PATIENTS</sub><br /><strong>71,518</strong></td>
    <td align="center" width="33%"><sub>HOSPITAL DAYS</sub><br /><strong>447,362</strong></td>
  </tr>
  <tr>
    <td align="center"><sub>ELIGIBLE ENCOUNTERS</sub><br /><strong>99,343</strong></td>
    <td align="center"><sub>EARLY READMISSIONS</sub><br /><strong>11,314</strong></td>
    <td align="center"><sub>RECORDED EARLY READMISSION</sub><br /><strong>11.39%</strong></td>
  </tr>
</table>

Run again:

```powershell
docker compose run --rm etl
```

The final numbers should be unchanged. Verify directly:

```powershell
Get-Content .\sql\04_verify.sql -Raw | docker compose exec -T db psql -v ON_ERROR_STOP=1 -U healthcare -d healthcare
```

Expected encounters: 101,766; patients: 71,518; hospital days: 447,362; eligible: 99,343; early: 11,314. The four foreign keys should be listed. Admission types: 8; admission sources: 17; discharge types: 26.

In Power BI Desktop, open the existing PBIX and click **Refresh / Actualizar**. The table `analytics.v_encounters` is unchanged, so the measures and visualizations remain usable. Import mode does not refresh automatically when the ETL runs.

## Optional transformation tests

<details>
<summary><strong>Expand unit test command and verification scope</strong></summary>

```powershell
docker compose run --rm --build etl python -m unittest discover -s tests -v
```

These tests use tiny simulated fixtures, not real patient records. The supplied version was checked locally for extraction, transformation, validation and Python syntax, plus the Compose structure. The project owner reported completing the local run; the supplied dashboard screenshots match the global reference indicators. No independent full Docker execution log or PBIX inspection is included here. Dependency ranges are bounded but not a fully locked environment.

</details>

> [!NOTE]
> No scheduler or cloud bill is needed. The next step, after successful local runs, is to package the same logical components into a cloud architecture.

<p align="center"><a href="README.md">Back to main project</a> &nbsp;&middot;&nbsp; <a href="#run-from-powershell">Run the ETL</a></p>
