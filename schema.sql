DROP DATABASE IF EXISTS fest_analytics_db;
CREATE DATABASE fest_analytics_db;
USE fest_analytics_db;

CREATE TABLE colleges (
    college_id VARCHAR(20) PRIMARY KEY,
    college_name VARCHAR(100) NOT NULL,
    city VARCHAR(50),
    type VARCHAR(50),
    contact_person VARCHAR(100),
    phone VARCHAR(20),
    status VARCHAR(30)
);

CREATE TABLE coordinators (
    coord_id VARCHAR(20) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    phone VARCHAR(20),
    calls_done INT DEFAULT 0,
    followups_done INT DEFAULT 0
);

CREATE TABLE events (
    event_id VARCHAR(20) PRIMARY KEY,
    event_name VARCHAR(100) NOT NULL,
    category VARCHAR(50),
    fee INT,
    capacity INT
);

CREATE TABLE registrations (
    reg_id VARCHAR(20) PRIMARY KEY,
    student_name VARCHAR(100),
    college_id VARCHAR(20),
    event_id VARCHAR(20),
    registration_date DATE,
    payment_status VARCHAR(20),
    referral_coord VARCHAR(20),
    FOREIGN KEY (college_id) REFERENCES colleges(college_id),
    FOREIGN KEY (event_id) REFERENCES events(event_id),
    FOREIGN KEY (referral_coord) REFERENCES coordinators(coord_id)
);

CREATE TABLE followups (
    followup_id VARCHAR(20) PRIMARY KEY,
    college_id VARCHAR(20),
    coord_id VARCHAR(20),
    date DATE,
    response VARCHAR(50),
    next_followup_date DATE,
    remarks VARCHAR(200),
    FOREIGN KEY (college_id) REFERENCES colleges(college_id),
    FOREIGN KEY (coord_id) REFERENCES coordinators(coord_id)
);

CREATE INDEX idx_reg_event ON registrations(event_id);
CREATE INDEX idx_reg_college ON registrations(college_id);
CREATE INDEX idx_reg_coord ON registrations(referral_coord);
CREATE INDEX idx_reg_payment ON registrations(payment_status);
CREATE INDEX idx_college_status ON colleges(status);
CREATE INDEX idx_followup_next_date ON followups(next_followup_date);