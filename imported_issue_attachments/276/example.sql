# 
#$Id: $
# 


CREATE TABLE Person (
  person_id INTEGER AUTO_INCREMENT,
  first_name CHAR(20) NULL,
  last_name CHAR(20) NULL,
  middle_initial CHAR(1) NULL,
  date_of_birth DATE NULL,
  salutation CHAR(4) NULL,
  PRIMARY KEY (person_id) 
) ENGINE=INNODB;

CREATE TABLE Teacher (
  teacher_id INTEGER NOT NULL AUTO_INCREMENT,
  person_id INTEGER NOT NULL,
  total_salary NUMERIC NULL,
  PRIMARY KEY(teacher_id),
  INDEX Teacher_FKIndex1(person_id),
  FOREIGN KEY(person_id)
    REFERENCES Person(person_id)
      ON DELETE NO ACTION
      ON UPDATE NO ACTION
) ENGINE=INNODB;



