import os
import csv
import json

# BDA MODULE 1 - PROGRAM 1
# Online Shopping Website Data Analysis

print("=" * 60)
print("       ONLINE SHOPPING DATA ANALYSIS")
print("=" * 60)

# Get the folder containing this Python script
folder = os.path.dirname(os.path.abspath(__file__))

files = {
    "Structured Data (CSV)": "customer_details.csv",
    "Semi-structured Data (JSON)": "transaction_records.json",
    "Unstructured Data (Text)": "product_reviews.txt"
}

print("\n1. STORAGE SIZE COMPARISON")
print("-" * 60)

for data_type, filename in files.items():

    filepath = os.path.join(folder, filename)

    size_bytes = os.path.getsize(filepath)
    size_kb = size_bytes / 1024

    print(f"\nData Type : {data_type}")
    print(f"File Name : {filename}")
    print(f"Size      : {size_bytes} bytes")
    print(f"Size      : {size_kb:.4f} KB")


# 2. ANALYZE CSV FILE
print("\n\n2. STRUCTURED DATA ANALYSIS")
print("-" * 60)

csv_path = os.path.join(folder, "customer_details.csv")

with open(csv_path, "r", newline="", encoding="utf-8") as file:
    reader = csv.DictReader(file)
    customers = list(reader)

print("Total Customers:", len(customers))
print("Columns:", list(customers[0].keys()))


# 3. ANALYZE JSON FILE
print("\n\n3. SEMI-STRUCTURED DATA ANALYSIS")
print("-" * 60)

json_path = os.path.join(folder, "transaction_records.json")

with open(json_path, "r", encoding="utf-8") as file:
    transactions = json.load(file)

print("Total Transactions:", len(transactions))
print("Transaction Details:")

for transaction in transactions:
    print(
        transaction["Transaction_ID"],
        transaction["Product"],
        transaction["Amount"]
    )


# 4. ANALYZE TEXT FILE
print("\n\n4. UNSTRUCTURED DATA ANALYSIS")
print("-" * 60)

text_path = os.path.join(folder, "product_reviews.txt")

with open(text_path, "r", encoding="utf-8") as file:
    reviews = file.read()

review_count = reviews.count("Review ")

print("Total Reviews:", review_count)
print("Total Characters:", len(reviews))
print("Review Content:")
print(reviews)


# 5. FINAL COMPARISON
print("\n\n5. FINAL ANALYSIS")
print("-" * 60)

print("CSV  : Easy to analyze because data is in rows and columns.")
print("JSON : Requires parsing to extract key-value information.")
print("TEXT : Requires text processing techniques such as NLP.")

print("\nAnalysis Completed Successfully!")
print("=" * 60)