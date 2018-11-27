-- Pure SQL script.

USE mysql_demo;

DROP TABLE IF EXISTS activity_participant;
DROP TABLE IF EXISTS user;
DROP TABLE IF EXISTS activity;

BEGIN; 
CREATE TABLE user (
	user_id INTEGER NOT NULL AUTO_INCREMENT, 
	name VARCHAR(50), 
	PRIMARY KEY (user_id)
)ENGINE=InnoDB;

CREATE TABLE activity (
	activity_id INTEGER NOT NULL AUTO_INCREMENT, 
	name VARCHAR(50), 
	PRIMARY KEY (activity_id)
)ENGINE=InnoDB;

CREATE TABLE activity_participant (
	activity_id INTEGER, 
	user_id INTEGER, 
	FOREIGN KEY(activity_id) REFERENCES activity (activity_id), 
	FOREIGN KEY(user_id) REFERENCES user (user_id)
)ENGINE=InnoDB;
COMMIT;

INSERT INTO activity (name) VALUES ('writing #0');
INSERT INTO activity (name) VALUES ('writing #1');
INSERT INTO activity (name) VALUES ('writing #2');
INSERT INTO activity (name) VALUES ('writing #3');
INSERT INTO user (name) VALUES ('Demo');
INSERT INTO user (name) VALUES ('Demo 2');
INSERT INTO activity_participant (activity_id, user_id) VALUES (1, 2);
INSERT INTO activity_participant (activity_id, user_id) VALUES (2, 2);
INSERT INTO activity_participant (activity_id, user_id) VALUES (3, 2);
INSERT INTO activity_participant (activity_id, user_id) VALUES (4, 2);
INSERT INTO activity_participant (activity_id, user_id) VALUES (2, 1);
INSERT INTO activity_participant (activity_id, user_id) VALUES (4, 1);
COMMIT;
BEGIN;

SELECT activity.activity_id AS activity_activity_id, 
       activity.name AS activity_name 
FROM activity, activity_participant AS activity_participant_1 
WHERE activity.activity_id = 2 
      AND activity.activity_id = activity_participant_1.activity_id 
      AND 1 = activity_participant_1.user_id;

-- Observed results:
--
-- With MySQL version 5.1.41-3ubuntu12.3:
--   $ mysql -u mysql_demo -pD3m0P4ssz mysql_demo < pure_sql.sql
--   activity_activity_id	activity_name
--   2	                        writing #1
--
-- With MySQL version 5.1.49-1ubuntu8:
--   $ mysql -u mysql_demo -pD3m0P4ssz mysql_demo < pure_sql.sql
--   [No output/Empty set]
