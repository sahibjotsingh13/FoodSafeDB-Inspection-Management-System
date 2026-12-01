USE foodsafedb;
-- 1 Restaurant count
SELECT COUNT(*) FROM restaurants;
-- 2 Restaurants by borough
SELECT borough,COUNT(*) AS n FROM restaurants GROUP BY borough;
-- 3 Historical grade distribution
SELECT grade,COUNT(*) AS n FROM inspections GROUP BY grade;
-- 4 Inner join
SELECT r.name,i.inspection_date,i.grade FROM restaurants r JOIN inspections i USING(camis);
-- 5 Left join (includes uninspected restaurants)
SELECT r.name,i.inspection_id FROM restaurants r LEFT JOIN inspections i USING(camis);
-- 6 Many-to-many join
SELECT i.inspection_date,v.code,v.description FROM inspections i JOIN inspection_violations iv USING(inspection_id) JOIN violations v USING(violation_id);
-- 7 Violation frequencies (citation rows, not unique inspections)
SELECT v.code,SUM(iv.source_row_count) AS n FROM violations v JOIN inspection_violations iv USING(violation_id) GROUP BY v.code ORDER BY n DESC;
-- 8 Average score by borough
SELECT r.borough,AVG(i.score) AS mean_score FROM restaurants r JOIN inspections i USING(camis) GROUP BY r.borough;
-- 9 HAVING
SELECT camis,COUNT(*) AS n FROM inspections GROUP BY camis HAVING COUNT(*)>=3;
-- 10 Scalar subquery
SELECT inspection_id,score FROM inspections WHERE score>(SELECT AVG(score) FROM inspections);
-- 11 EXISTS correlated subquery
SELECT r.camis,r.name FROM restaurants r WHERE EXISTS (SELECT 1 FROM inspections i WHERE i.camis=r.camis AND i.grade='A');
-- 12 NOT EXISTS
SELECT r.camis,r.name FROM restaurants r WHERE NOT EXISTS (SELECT 1 FROM inspections i WHERE i.camis=r.camis);
-- 13 Monthly totals
SELECT DATE_FORMAT(inspection_date,'%Y-%m') AS month,COUNT(*) AS n FROM inspections GROUP BY month ORDER BY month;
-- 14 Distinct codes
SELECT COUNT(DISTINCT code) AS codes FROM violations;
-- 15 View
SELECT * FROM restaurant_inspection_summary ORDER BY last_inspection DESC;
-- 16 Index examination
SHOW INDEX FROM inspections;
-- 17 Explain an indexed lookup
EXPLAIN SELECT * FROM inspections WHERE camis=(SELECT MIN(camis) FROM restaurants) ORDER BY inspection_date;
-- 18 Due follow-ups
SELECT * FROM follow_ups WHERE status<>'Closed' AND due_date<CURRENT_DATE;
-- 19 Transaction and rollback demonstration (no persistent change)
START TRANSACTION;
INSERT INTO follow_ups(inspection_id,notes,due_date,status) SELECT inspection_id,'Rollback demo',CURRENT_DATE,'Open' FROM inspections LIMIT 1;
ROLLBACK;
-- 20 Transaction and commit (read-only so it does not create demo follow-ups)
START TRANSACTION;
SELECT COUNT(*) FROM follow_ups;
COMMIT;
-- Real write commits are implemented in db.py and CRUD in service.py.
