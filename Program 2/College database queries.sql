-- MODULE 1: COLLEGE STUDENT DATABASE
CREATE DATABASE CollegeDB;
USE CollegeDB;
CREATE TABLE Students (
    Student_ID INT PRIMARY KEY,
    Name VARCHAR(50) NOT NULL,
    Department VARCHAR(20),
    Age INT,
    CGPA DECIMAL(3,2)
);
INSERT INTO Students
(Student_ID, Name, Department, Age, CGPA)
VALUES
(101, 'Rahul', 'CSE', 21, 9.20),
(102, 'Sneha', 'ECE', 22, 8.80),
(103, 'Vikram', 'CSE', 21, 9.00),
(104, 'Divya', 'ISE', 20, 8.60),
(105, 'Rohan', 'EEE', 22, 9.40);

SELECT * FROM Students;

SELECT * FROM Students
WHERE Department = 'CSE';

SELECT COUNT(*) AS Total_Students
FROM Students;