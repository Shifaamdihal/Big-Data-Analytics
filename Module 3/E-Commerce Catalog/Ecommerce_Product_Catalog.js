// MODULE 3 - PRACTICAL 3: Dynamic E-Commerce Product Catalog
// Run with: mongosh --file 3_Ecommerce_Product_Catalog.js
// WARNING: db.products.drop() removes the existing products collection before recreating it.

use("EcommerceDB");

db.products.drop();
db.createCollection("products");

db.products.insertMany([
  {
    sku: "ELEC-001", title: "Laptop", brand: "Aster", category: "Electronics",
    department: "Technology", base_price: 55000, inventory_count: 20,
    attributes: { warranty_period_months: 24, voltage: 220, processor: "i5", ram_gb: 16 }
  },
  {
    sku: "ELEC-002", title: "Smartphone", brand: "Nova", category: "Electronics",
    department: "Technology", base_price: 25000, inventory_count: 15,
    attributes: { warranty_period_months: 12, voltage: 220, storage_gb: 128 }
  },
  {
    sku: "APP-001", title: "Cotton Shirt", brand: "Urban", category: "Apparel",
    department: "Fashion", base_price: 1200, inventory_count: 50,
    attributes: { size: "M", colour: "Blue", material: "Cotton" }
  },
  {
    sku: "APP-002", title: "Jeans", brand: "DenimCo", category: "Apparel",
    department: "Fashion", base_price: 1800, inventory_count: 30,
    attributes: { size: "32", colour: "Black", material: "Denim" }
  },
  {
    sku: "GRO-001", title: "Apples", brand: "FreshFarm", category: "Groceries",
    department: "Food", base_price: 180, inventory_count: 100,
    attributes: { weight: "1 kg", expiry_date: ISODate("2026-11-15"), refrigerated: false }
  },
  {
    sku: "GRO-002", title: "Milk", brand: "DailyDairy", category: "Groceries",
    department: "Food", base_price: 60, inventory_count: 80,
    attributes: { volume: "1 L", expiry_date: ISODate("2026-11-05"), refrigerated: true }
  }
]);

print("All product documents:");
printjson(db.products.find({}, { _id: 0 }).toArray());

// Required compound and wildcard indexes
db.products.createIndex({ category: 1, base_price: 1 });
db.products.createIndex({ "attributes.$**": 1 });

print("Product indexes:");
printjson(db.products.getIndexes());

// Products with warranty of at least 12 months
print("Products with warranty of at least 12 months:");
printjson(db.products.find(
  { "attributes.warranty_period_months": { $gte: 12 } },
  { _id: 0, sku: 1, title: 1, "attributes.warranty_period_months": 1 }
).toArray());

// Products with low inventory
print("Products with inventory below 25:");
printjson(db.products.find(
  { inventory_count: { $lt: 25 } },
  { _id: 0, sku: 1, title: 1, inventory_count: 1 }
).toArray());

// Products made of cotton
print("Products with material Cotton:");
printjson(db.products.find(
  { "attributes.material": "Cotton" },
  { _id: 0, sku: 1, title: 1, attributes: 1 }
).toArray());

// Stock valuation by department
print("Stock valuation by department:");
printjson(db.products.aggregate([
  {
    $group: {
      _id: "$department",
      total_items: { $sum: "$inventory_count" },
      stock_valuation: {
        $sum: { $multiply: ["$base_price", "$inventory_count"] }
      },
      average_product_price: { $avg: "$base_price" }
    }
  },
  { $sort: { _id: 1 } }
]).toArray());
