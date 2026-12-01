CREATE DATABASE IF NOT EXISTS foodsafedb CHARACTER SET utf8mb4;
USE foodsafedb;
CREATE TABLE IF NOT EXISTS restaurants (
 camis BIGINT PRIMARY KEY, name VARCHAR(255), borough VARCHAR(100), building VARCHAR(100), street VARCHAR(255), zipcode VARCHAR(20), cuisine VARCHAR(255), INDEX idx_borough (borough), INDEX idx_name (name)
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS inspections (
 inspection_id CHAR(64) PRIMARY KEY, camis BIGINT NOT NULL, inspection_date DATE NOT NULL, inspection_type VARCHAR(255), action VARCHAR(255), score INT, grade VARCHAR(20), grade_date DATE, FOREIGN KEY (camis) REFERENCES restaurants(camis), INDEX idx_rest_date (camis, inspection_date), INDEX idx_grade (grade)
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS violations (
 violation_id CHAR(64) PRIMARY KEY, code VARCHAR(30) NOT NULL, description TEXT, critical_flag VARCHAR(50), INDEX idx_code (code)
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS inspection_violations (
 inspection_id CHAR(64) NOT NULL, violation_id CHAR(64) NOT NULL, source_row_count INT NOT NULL CHECK (source_row_count > 0), PRIMARY KEY(inspection_id, violation_id), FOREIGN KEY(inspection_id) REFERENCES inspections(inspection_id), FOREIGN KEY(violation_id) REFERENCES violations(violation_id), INDEX idx_violation (violation_id)
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS follow_ups (
 follow_up_id INT AUTO_INCREMENT PRIMARY KEY, inspection_id CHAR(64) NOT NULL, notes VARCHAR(1000) NOT NULL, due_date DATE NOT NULL, status ENUM('Open','In progress','Closed') NOT NULL DEFAULT 'Open', created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY(inspection_id) REFERENCES inspections(inspection_id), INDEX idx_status_due(status, due_date), CHECK (CHAR_LENGTH(TRIM(notes)) > 0)
) ENGINE=InnoDB;
CREATE OR REPLACE VIEW restaurant_inspection_summary AS
SELECT r.camis,r.name,r.borough,COUNT(i.inspection_id) AS inspection_count,AVG(i.score) AS average_score,MAX(i.inspection_date) AS last_inspection
FROM restaurants r LEFT JOIN inspections i ON r.camis=i.camis GROUP BY r.camis,r.name,r.borough;
