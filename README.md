# FoodSafeDB

**Food Safety Inspection and Compliance Management System**

FoodSafeDB provides a centralized interface for analyzing restaurant inspection records and managing compliance follow-ups. The application imports public inspection data into a relational MySQL database, with a Streamlit dashboard for inspection trends, restaurant search and follow-up tracking.

## Features

- Inspection dashboard with historical grade distributions, violation frequencies and restaurant counts by borough.
- Restaurant search by name, CAMIS identifier, borough and historical inspection grade.
- Inspection history, including inspection dates, scores, grades, actions and associated violations.
- Follow-up management with notes, due dates, status tracking and create, read, update and delete operations.
- Relational data model with primary, foreign and composite keys, indexes and integrity constraints.
- Parameterized SQL queries, separate database accounts and transactional writes.

## Technology stack

| Component | Technology |
| --- | --- |
| Application | Python 3.11+ |
| Database | MySQL 8.0+, InnoDB |
| Data access | SQL, MySQL Connector/Python |
| Interface | Streamlit |
| Data processing | Pandas, Requests |
| Configuration | python-dotenv |
| Testing | Python unittest |

## Dataset

Source: [NYC Department of Health and Mental Hygiene — Restaurant Inspection Results](https://data.cityofnewyork.us/d/43nn-pn8j).

The following counts were recorded during the local import on December 1, 2026.

| Metric | Count |
| --- | ---: |
| Source records | 4,995 |
| Restaurants | 506 |
| Inspections | 1,607 |
| Violation variants | 100 |
| Inspection–violation associations | 4,895 |
| Violation citation rows | 4,900 |
| Uninspected source rows | 50 |

The importer retrieves an ordered sample of up to 5,000 source rows and excludes an incomplete restaurant group at the sampling boundary. It preserves the selected source records in a local JSON snapshot and generates an import report containing record counts, a timestamp and a SHA-256 digest.

The counts describe the imported sample, not the entire city. As the public dataset changes, subsequent imports may produce different results. Data reuse is subject to the [NYC Open Data terms](https://data.cityofnewyork.us/stories/s/Terms-of-Use/k9k7-3cje).

## Database design

```mermaid
erDiagram
    RESTAURANTS ||--o{ INSPECTIONS : receives
    INSPECTIONS ||--o{ INSPECTION_VIOLATIONS : contains
    VIOLATIONS ||--o{ INSPECTION_VIOLATIONS : describes
    INSPECTIONS ||--o{ FOLLOW_UPS : references

    RESTAURANTS {
        bigint camis PK
    }
    INSPECTIONS {
        char inspection_id PK
        bigint camis FK
        date inspection_date
    }
    VIOLATIONS {
        char violation_id PK
        varchar code
    }
    INSPECTION_VIOLATIONS {
        char inspection_id PK,FK
        char violation_id PK,FK
        int source_row_count
    }
    FOLLOW_UPS {
        int follow_up_id PK
        char inspection_id FK
        date due_date
        varchar status
    }
```

| Table | Responsibility |
| --- | --- |
| `restaurants` | Establishment profiles indexed by CAMIS |
| `inspections` | Inspection events and outcomes |
| `violations` | Violation codes, descriptions and criticality |
| `inspection_violations` | Many-to-many inspection and violation associations, including citation counts |
| `follow_ups` | Local follow-up records linked to inspections |

The composite key in the junction table prevents duplicate associations. Foreign keys enforce referential integrity, and indexes support restaurant search, inspection history and follow-up queries. The schema also provides an aggregate restaurant inspection summary view.

## Architecture

```mermaid
flowchart LR
    API["NYC Open Data API"] --> Import["Data importer"]
    Import --> Snapshot["Local JSON snapshot"]
    Import --> DB[("MySQL")]
    DB <--> Access["Database access layer"]
    Access <--> Service["Food safety service"]
    Service <--> UI["Streamlit dashboard"]
    Access <--> UI
```

| Path | Description |
| --- | --- |
| `app.py` | Dashboard, search, inspection history and follow-up interface |
| `db.py` | Database connections, query execution and transaction management |
| `service.py` | Restaurant queries, follow-up operations and input validation |
| `import_data.py` | Source retrieval, normalization and database import |
| `sql/schema.sql` | Table definitions, constraints, indexes and view |
| `sql/examples.sql` | SQL query reference |
| `sql/permissions.example.sql` | Database account permissions template |
| `tests/` | Unit and MySQL integration tests |

## Installation

### 1. Clone and install dependencies

Install Python 3.11 or newer and MySQL Server 8.0 or newer. Ensure MySQL is running. In Windows PowerShell:

```powershell
git clone https://github.com/sahibjotsingh13/FoodSafeDB-Inspection-Management-System.git
cd FoodSafeDB-Inspection-Management-System

python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 2. Configure MySQL

Execute `sql/schema.sql` as a MySQL administrator using MySQL Workbench or the MySQL client.

Copy `sql/permissions.example.sql` to `sql/permissions.local.sql`. Replace the two password placeholders with separate, strong passwords and execute the local script as an administrator. The application account can read source data and modify follow-ups; the import account can insert source records.

Create the environment configuration:

```powershell
Copy-Item .env.example .env
```

Set `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `IMPORT_DB_USER` and `IMPORT_DB_PASSWORD` in `.env`. Keep the default database name unless the schema and grants are adjusted accordingly. Local credentials must not be committed.

### 3. Import inspection records

```powershell
.\.venv\Scripts\python.exe import_data.py --limit 5000
```

The importer requires internet access. An existing source JSON file can also be supplied with `--from-json`. It refuses to overwrite an already populated source database. See `data/import_report.json` for the actual import results.

### 4. Run the application

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501).

## SQL reference

The [SQL examples](sql/examples.sql) include 20 queries covering joins, aggregates, grouping, subqueries, views, index usage, execution plans and transactions.

For example, retrieve the number of inspections by restaurant:

```sql
SELECT r.camis, r.name, COUNT(i.inspection_id) AS inspection_count
FROM restaurants AS r
LEFT JOIN inspections AS i ON r.camis = i.camis
GROUP BY r.camis, r.name
ORDER BY inspection_count DESC;
```

## Testing

Run the unit tests and, after configuring and importing the database, the integration tests:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m tests.integration_mysql
```

Local validation on Windows with Python 3.12.10 and MySQL 8.4 recorded the following results:

| Check | Result |
| --- | --- |
| Python compilation | Passed |
| Unit tests | 10/10 passed |
| MySQL CRUD integration | Passed |
| Transaction rollback | Passed |
| Public dataset import | 4,995 records |
| Dashboard execution | Verified |

## Data integrity and deployment scope

The application does not modify imported inspection records. Local follow-ups are separate from official NYC inspection and enforcement records.

Inspection identifiers are derived from inspection-level source attributes because the public dataset does not expose a unique inspection identifier. Identical source attributes may therefore be grouped together. The importer treats the date `1900-01-01` as an uninspected establishment indicator and retains repeated violation citations as counts. Conflicting establishment attributes are resolved using the last ordered source row; the original values remain available in the local snapshot.

Historical grades do not establish current compliance status. FoodSafeDB is independently maintained and is not affiliated with NYC DOHMH. The current deployment is intended for local single-user operation and does not provide application-level authentication.
