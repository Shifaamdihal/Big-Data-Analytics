// BDA MODULE 1
// College Student Database Migration
// Insert five student documents

use CollegeDB

db.Students.insertMany([
    {
        Student_ID: 101,
        Name: "Ravi",
        Department: "CSE",
        Age: 21,
        CGPA: 8.90
    },
    {
        Student_ID: 102,
        Name: "Anu",
        Department: "ECE",
        Age: 22,
        CGPA: 9.10
    },
    {
        Student_ID: 103,
        Name: "Kiran",
        Department: "CSE",
        Age: 21,
        CGPA: 8.50
    },
    {
        Student_ID: 104,
        Name: "Priya",
        Department: "ISE",
        Age: 20,
        CGPA: 9.30
    },
    {
        Student_ID: 105,
        Name: "Arjun",
        Department: "EEE",
        Age: 22,
        CGPA: 8.70
    }
]);

// Retrieve all student documents

db.Students.find({});

// Retrieve students belonging to CSE
db.Students.find({
    Department: "CSE"
});

// Count total student documents
db.Students.countDocuments({});