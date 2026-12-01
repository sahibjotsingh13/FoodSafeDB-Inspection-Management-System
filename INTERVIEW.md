# FoodSafeDB | Mphasis software engineering interview

## One-minute explanation
FoodSafeDB is a relational database application for exploring New York City's public restaurant inspection dataset. I designed five related tables for restaurant details, inspections, violation definitions, inspection–violation associations and independently managed follow-ups. Python imports the source records and separates repeated fields into normalized tables. MySQL provides referential integrity and supports joins, aggregation, subqueries and transactions. The Streamlit interface provides historical grades, violation frequencies, restaurant search and local CRUD management. SQL inputs are parameterized and credentials are kept outside the source code. Official inspection data remains read-only for the application. The project demonstrates DBMS and Python software engineering without machine learning. Before the interview, run the application yourself and state the actual imported counts and verified features only.

## Walkthrough
1. `sql/schema.sql`: five InnoDB tables, primary/foreign/composite keys, secondary indexes and an aggregate view. Start here to explain the design.
2. `import_data.py`: `fetch()` requests ordered records and avoids a partial restaurant group at the cutoff. `normalize()` uses dictionaries and a Counter to group repeated records, creates deterministic IDs and treats the 1900 sentinel as uninspected. It preserves the source JSON and loads parent tables before junction rows in a single transaction; it then writes a counts report.
3. `db.py`: `Database` reads environment variables. `transaction()` opens a connection and dictionary cursor, commits on success, rolls back on failure and closes resources. `query()` returns rows; `execute()` returns the affected row count.
4. `service.py`: `FoodSafetyService` receives a database dependency; search uses LIKE and EXISTS, history/citations use SELECT and joins, follow-up CRUD validates inputs and sends bound parameters.
5. `app.py`: Streamlit chooses a page, uses the service or database to query data, converts result lists to Pandas DataFrames, and renders statistics and forms. Streamlit reruns on interaction. Delete requires explicit checkbox confirmation.
6. `sql/examples.sql`: practice 20 SQL examples. `tests/test_logic.py` covers grouping, duplicates, sentinel, validation and binding using synthetic fixtures/mocks; `tests/integration_mysql.py` exercises real MySQL CRUD and rollback when run locally.

## 40 questions and concise answers
1. **What problem does FoodSafeDB solve?** Historical inspection exploration and independent follow-up tracking in a structured database.
2. **Why MySQL?** It supports relational constraints, transactions, indexes and SQL analytics.
3. **Why not CSV alone?** CSV has no built-in cross-table referential integrity or concurrent transaction semantics.
4. **What is CAMIS?** The NYC source establishment identifier, used as the restaurant primary key.
5. **What is a primary key?** A unique, non-null identifier for a row.
6. **What is a foreign key?** A constraint linking a child record to an existing parent record.
7. **What is the composite key here?** `(inspection_id, violation_id)` in the junction table.
8. **Why a junction table?** An inspection can contain many violation variants; each variant can appear in many inspections.
9. **What is cardinality?** The permitted relationship multiplicity, e.g. one restaurant to many inspections.
10. **What is 1NF?** Each attribute is atomic for its chosen domain; no repeating groups in a single row.
11. **What is 2NF?** 1NF plus every non-key attribute depends on the whole candidate key, not a proper subset.
12. **What is 3NF?** For every nontrivial functional dependency, the determinant is a superkey or the dependent is a prime attribute. In practice remove non-key transitive dependencies where applicable.
13. **What is an update anomaly?** Repeated restaurant details could become inconsistent if only some source rows were edited.
14. **Why keep the original JSON?** Provenance, field fidelity and auditability; the normalized schema is a selected projection.
15. **How are inspection IDs derived?** A SHA-256 hash of CAMIS and inspection-level attributes; it is an approximation because no public inspection identifier is supplied.
16. **How do you treat repeated citations?** Group the same inspection/violation variant and retain its source row count.
17. **What if there is no violation?** Keep the inspection and omit its junction rows.
18. **What does 1900-01-01 mean?** It is an uninspected establishment sentinel, not an actual historical inspection.
19. **INNER vs LEFT JOIN?** INNER returns matched rows; LEFT also retains unmatched rows from the left side.
20. **WHERE vs HAVING?** WHERE filters input rows; HAVING filters aggregated groups.
21. **GROUP BY use?** Count grades, boroughs or violation-code frequencies.
22. **COUNT(*) vs COUNT(column)?** COUNT(*) counts rows; COUNT(column) excludes NULL values.
23. **What is a correlated subquery?** It references the outer row, e.g. EXISTS for an inspection of the current CAMIS.
24. **What is a view?** A stored query definition; the project uses an aggregate restaurant summary view.
25. **What is an index?** A data structure that can speed lookups/order operations at the cost of storage and maintenance.
26. **Why index (camis, inspection_date)?** It supports history retrieval by restaurant and date; the leftmost CAMIS prefix is also useful.
27. **What does EXPLAIN show?** Optimizer estimates and access methods such as selected indexes, scans and join order.
28. **What is a transaction?** A logical unit of database operations committed together or rolled back.
29. **Explain ACID.** Atomicity, consistency, isolation and durability; each addresses a different transaction guarantee.
30. **How does rollback work here?** Any exception in the transaction context invokes `conn.rollback()` before cleanup.
31. **What is SQL injection?** Input changing query structure; placeholders and bound values prevent this in the app's queries.
32. **How are source records protected?** UI has no source-write paths; app database grants restrict writes to follow-ups.
33. **What is CRUD?** Create, read, update and delete; all four apply to local notes only.
34. **What is a Python class/object?** A class defines behavior and state; an object is an instance of it.
35. **What is encapsulation?** Group related behavior and state behind an interface, as Database exposes query/execute.
36. **What is dependency injection?** The service receives its Database instance rather than constructing it internally; tests can pass a mock.
37. **Did you implement inheritance or polymorphism?** No custom inheritance is needed; separation and composition are sufficient. A mock can substitute for the database interface in tests.
38. **What is a context manager?** It handles setup and cleanup around a with-block; here it manages commit, rollback and connection cleanup.
39. **Why Pandas and Streamlit?** DataFrames organize SQL result rows for tables/charts; Streamlit rapidly renders a simple Python UI.
40. **What are limitations and next steps?** A convenience sample, approximate inspection identity, no production authentication, and a changing source. A future version could use a fuller source import, stronger provenance and authenticated roles.

## Two-hour learning roadmap
| Time | Activity |
|---|---|
| 0–20 min | Draw the five-table ER model and explain all keys; explain 1NF–3NF. |
| 20–45 min | Execute INNER/LEFT JOIN, GROUP BY, HAVING, EXISTS and view examples. |
| 45–65 min | Explain `db.py`, ACID, indexes, EXPLAIN, placeholders, commit and rollback. |
| 65–85 min | Explain `normalize()` and trace two source rows through the schema. |
| 85–105 min | Run the dashboard and demo search, history and local CRUD; record actual counts. |
| 105–120 min | Speak the one-minute explanation twice, review questions 15, 29, 32 and 40. |

## Resume bullets (use only once personally verified and understood)
- Developed a Python–MySQL food inspection management application with a five-table relational schema, primary/foreign keys, composite keys and indexes.
- Implemented raw SQL joins, aggregations, subqueries and transactional CRUD for local compliance follow-ups using parameterized queries and validation.
- Built a Streamlit/Pandas dashboard for historical restaurant grades, violation frequencies, search filters and inspection history using NYC public inspection data.
