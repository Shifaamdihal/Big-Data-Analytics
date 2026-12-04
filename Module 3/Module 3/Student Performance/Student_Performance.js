// MODULE 3 - PRACTICAL 2: Student Performance Analysis
// Run with: mongosh --file 2_Student_Performance.js
// WARNING: db.Student.drop() removes the existing Student collection before recreating it.

use("StudentDB");

db.Student.drop();
db.createCollection("Student");

db.Student.insertMany([
  { student_id: 1, name: "Asha", department: "CSE", marks: 92 },
  { student_id: 2, name: "Rahul", department: "ISE", marks: 78 },
  { student_id: 3, name: "Sneha", department: "CSE", marks: 88 },
  { student_id: 4, name: "Kiran", department: "ECE", marks: 75 },
  { student_id: 5, name: "Megha", department: "ISE", marks: 95 },
  { student_id: 6, name: "Arun", department: "CSE", marks: 84 }
]);

print("Students scoring above 80, sorted by marks (descending):");
printjson(
  db.Student.find(
    { marks: { $gt: 80 } },
    { _id: 0, student_id: 1, name: 1, department: 1, marks: 1 }
  ).sort({ marks: -1 }).toArray()
);
