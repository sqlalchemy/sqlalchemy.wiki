CREATE DATABASE `partition_test`;
USE `partition_test`;

DROP TABLE IF EXISTS `account_workflows_history`;
CREATE TABLE `account_workflows_history` (
    `actual_action_time_utc` TIMESTAMP NOT NULL,
    `action_result` VARCHAR(100),
    PRIMARY KEY (`actual_action_time_utc`))
ENGINE=InnoDB DEFAULT CHARSET=ascii
PARTITION BY RANGE (UNIX_TIMESTAMP(actual_action_time_utc)) (
        PARTITION p201112 VALUES LESS THAN (UNIX_TIMESTAMP('2012-01-01 00:00:00')),
        PARTITION p201201 VALUES LESS THAN (UNIX_TIMESTAMP('2012-02-01 00:00:00')),
        PARTITION p201202 VALUES LESS THAN (UNIX_TIMESTAMP('2012-03-01 00:00:00')),
        PARTITION p209912 VALUES LESS THAN (MAXVALUE));
