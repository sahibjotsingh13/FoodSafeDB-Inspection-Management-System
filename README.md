# FoodSafeDB — Food Safety Inspection and Compliance Management System

A compact educational DBMS project for exploring historical NYC food inspections and managing independent local follow-up notes. No AI/ML, ORM, or official city affiliation.

## Source and scope
- NYC DOHMH [official dataset](https://data.cityofnewyork.us/d/43nn-pn8j), Socrata endpoint `https://data.cityofnewyork.us/resource/43nn-pn8j.json`.
- [NYC Open Data Terms](https://data.cityofnewyork.us/stories/s/Terms-of-Use/k9k7-3cje) and [NYC FAQ](https://www.nyc.gov/opendata/get-started/FAQs). Public data is available for reuse subject to portal terms and supplied without accuracy/completeness warranties. Cite source, sample date, and transformation; no city endorsement implied. Terms and public listing checked 2026-12-01.
- Importer requests 5,001 ordered rows; keeps up to 5,000 and drops a final restaurant if cut mid-group. This is a convenience sample (not random or representative). The portal may change between runs. Exact records are preserved as an immutable-by-convention JSON snapshot; local data folder is ignored by Git. The snapshot contains all source fields, while the relational model projects selected fields. 1900-01-01 is a no-inspection sentinel; such restaurants remain but receive no inspection. A deterministic hash of CAMIS/date/type/action/score/grade/grade date approximates inspection identity (source has no public inspection ID); ambiguous identical inspections cannot be distinguished. Code/description/critical flag define violation variants, and repeated citations retain a count. If restaurant attributes conflict, last ordered row wins in the normalized current profile; original variants remain in snapshot. No official rows can be edited through the UI. Reimport into an already populated database is refused.
**Verified local import results (December 1, 2026):**

| Metric | Count |
|---|---:|
| Original source records | 4,995 |
| Restaurants | 506 |
| Inspections | 1,607 |
| Violation variants | 100 |
| Inspection-violation links | 4,895 |
| Citation rows | 4,900 |

These counts describe the imported sample, not all NYC restaurants.

## ER diagram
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
 }
 VIOLATIONS {
 char violation_id PK
 }
 INSPECTION_VIOLATIONS {
 char inspection_id PK,FK
 char violation_id PK,FK
 int source_row_count
 }
 FOLLOW_UPS {
 int follow_up_id PK
 char inspection_id FK
 }
```
Each restaurant has one profile, inspection fields are stored once per derived identity, violation descriptions are separated from the junction, and local notes are isolated. The composite key enforces one link per inspection/violation variant. FKs enforce referential integrity. This is a normalized projection of the public source, not a claim that all source fields are in 3NF.

## Architecture
`NYC API → import_data.py → MySQL tables ← db.py ← service.py ← app.py (Streamlit/Pandas)`

## Installation (Windows PowerShell; Python 3.11+, MySQL 8.0+)
1. Install and start MySQL Server and Python. Open terminal in the extracted project directory.
2. `python -m venv .venv` then `.venv\Scripts\Activate.ps1` (if activation is blocked, use `.venv\Scripts\python.exe` directly).
3. `python -m pip install -r requirements.txt`
4. Run `sql/schema.sql` as MySQL administrator via MySQL Workbench (open file, execute all). Copy `sql/permissions.example.sql` to `sql/permissions.local.sql`, replace passwords with unique local values, and execute in Workbench. Do not share the edited file. Use the default DB_NAME unless you also change schema and grants.
5. `Copy-Item .env.example .env` then enter the credentials for the app and importer in `.env` using a text editor. Never upload this file.
6. `python import_data.py --limit 5000` (Internet required; optional `--from-json` accepts an authentic locally downloaded JSON export). Check `data/import_report.json` for measured values.
7. `python -m streamlit run app.py` and open http://localhost:8501.
8. `python -m unittest discover -s tests -v` and `python -m tests.integration_mysql` (integration requires live MySQL and the data import).

## SQL examples
See `sql/examples.sql` for 20 numbered examples: joins, aggregates, group/having, subqueries, views, indexes, EXPLAIN, transactions, commit/rollback. All UI user inputs are passed as bound parameters; no dynamic user SQL. `service.py` implements local CRUD, `db.py` wraps operations in commit/rollback. The app account receives SELECT on source tables and write rights only on local follow-ups. The sample is for local single-user educational use, not an authenticated production service.

## Screenshots and verification
No fabricated screenshots. Once the app runs, capture the Overview, Restaurant explorer, and Local follow-ups pages, save them under `screenshots/` (avoid personal notes), and link them here. Unit tests use clearly synthetic fixtures only; see TESTING.md. Live dataset import, MySQL integration and dashboard rendering were subsequently verified on Windows.

## GitHub
After verifying locally and confirming public visibility, use GitHub Desktop or GitHub CLI. Example: `gh auth login`, then `gh repo create FoodSafeDB-Inspection-Management-System --public --source=. --remote=origin --push` from the repository root. Verify with `gh repo view --json url,visibility` and `git ls-remote origin HEAD`. Never publish credentials or local notes. If using the source ZIP, initialize Git and commit source files first; the optional git bundle preserves the supplied history.
