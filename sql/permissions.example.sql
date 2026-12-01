-- Run as administrator; substitute a strong unique password for each placeholder locally.
-- Never commit the edited copy. These accounts need only the listed privileges.
CREATE USER 'foodsafedb_app'@'localhost' IDENTIFIED BY 'REPLACE_LOCALLY';
GRANT SELECT ON foodsafedb.* TO 'foodsafedb_app'@'localhost';
GRANT INSERT, UPDATE, DELETE ON foodsafedb.follow_ups TO 'foodsafedb_app'@'localhost';
CREATE USER 'foodsafedb_import'@'localhost' IDENTIFIED BY 'REPLACE_LOCALLY_TOO';
GRANT SELECT ON foodsafedb.* TO 'foodsafedb_import'@'localhost';
GRANT INSERT ON foodsafedb.restaurants TO 'foodsafedb_import'@'localhost';
GRANT INSERT ON foodsafedb.inspections TO 'foodsafedb_import'@'localhost';
GRANT INSERT ON foodsafedb.violations TO 'foodsafedb_import'@'localhost';
GRANT INSERT ON foodsafedb.inspection_violations TO 'foodsafedb_import'@'localhost';
