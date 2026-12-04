// MODULE 3 - PRACTICAL 1: Library Management System
// Run with: mongosh --file 1_Library_Management.js
// WARNING: db.Books.drop() removes the existing Books collection before recreating it.

use("LibraryDB");

db.Books.drop();
db.createCollection("Books");

db.Books.insertMany([
  { book_id: 101, title: "Java Programming", author: "James Gosling", category: "Programming", price: 550, available: true },
  { book_id: 102, title: "Python Basics", author: "Guido Rossum", category: "Programming", price: 450, available: true },
  { book_id: 103, title: "DBMS", author: "Raghu Ramakrishnan", category: "Database", price: 650, available: true },
  { book_id: 104, title: "Computer Networks", author: "Andrew Tanenbaum", category: "Networking", price: 600, available: false },
  { book_id: 105, title: "Operating Systems", author: "Abraham Silberschatz", category: "Operating Systems", price: 700, available: true }
]);

print("All books:");
printjson(db.Books.find({}, { _id: 0 }).toArray());

db.Books.updateOne(
  { book_id: 102 },
  { $set: { author: "Guido van Rossum" } }
);

print("Updated book 102:");
printjson(db.Books.findOne({ book_id: 102 }, { _id: 0 }));

db.Books.deleteOne({ book_id: 104 });

print("Final books (book 104 deleted):");
printjson(db.Books.find({}, { _id: 0 }).sort({ book_id: 1 }).toArray());
