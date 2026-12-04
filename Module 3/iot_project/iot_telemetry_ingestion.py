import asyncio
import csv
import os
from datetime import datetime, timezone

from pymongo import UpdateOne
from pymongo import AsyncMongoClient


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

CSV_FILE = "iot_telemetry_ids.csv"

MONGO_URI = "mongodb://localhost:27017"
DATABASE_NAME = "IoTDB"
COLLECTION_NAME = "telemetry_buckets"

BATCH_SIZE = 500

# Set True for a fresh run.
# This clears only the telemetry_buckets collection.
RESET_COLLECTION = True

SENSOR_FIELDS = [
    "co",
    "humidity",
    "light",
    "lpg",
    "motion",
    "smoke",
    "temp"
]


# --------------------------------------------------
# TIMESTAMP CONVERSION
# --------------------------------------------------

def parse_timestamp(value):
    value = str(value).strip()

    if not value:
        return None

    # Handle Unix timestamps.
    try:
        number = float(value)

        if number > 100000000000:
            return datetime.fromtimestamp(
                number / 1000,
                tz=timezone.utc
            )

        if number > 1000000000:
            return datetime.fromtimestamp(
                number,
                tz=timezone.utc
            )

    except ValueError:
        pass

    # Handle ISO date/time strings.
    try:
        value = value.replace("Z", "+00:00")
        result = datetime.fromisoformat(value)

        if result.tzinfo is None:
            result = result.replace(tzinfo=timezone.utc)

        return result.astimezone(timezone.utc)

    except ValueError:
        return None


# --------------------------------------------------
# SENSOR VALUE CONVERSION
# --------------------------------------------------

def convert_number(value):
    value = str(value).strip()

    if value == "":
        return None

    try:
        return float(value)
    except ValueError:
        return None


# --------------------------------------------------
# MAIN ASYNCHRONOUS INGESTION
# --------------------------------------------------

async def main():

    if not os.path.exists(CSV_FILE):
        print("ERROR: CSV dataset not found.")
        return

    client = AsyncMongoClient(MONGO_URI)

    try:
        await client.admin.command("ping")
        print("MongoDB connection successful.")

        database = client[DATABASE_NAME]
        collection = database[COLLECTION_NAME]

        if RESET_COLLECTION:
            await collection.delete_many({})
            print("Previous telemetry documents cleared.")

        operations = []

        total_rows = 0
        valid_rows = 0
        skipped_rows = 0

        with open(
            CSV_FILE,
            "r",
            encoding="utf-8-sig",
            newline=""
        ) as file:

            reader = csv.DictReader(file)

            required_columns = {
                "ts", "device", "device_id",
                "timestamp", "label", "attack_type",
                *SENSOR_FIELDS
            }

            actual_columns = set(reader.fieldnames or [])

            missing = required_columns - actual_columns

            if missing:
                raise ValueError(
                    f"Missing CSV columns: {sorted(missing)}"
                )

            for row in reader:

                total_rows += 1

                # Use timestamp first, then ts.
                event_time = (
                    parse_timestamp(row.get("timestamp"))
                    or parse_timestamp(row.get("ts"))
                )

                if event_time is None:
                    skipped_rows += 1
                    continue

                device_id = (
                    row.get("device_id", "").strip()
                    or row.get("device", "").strip()
                )

                if not device_id:
                    skipped_rows += 1
                    continue

                device_name = row.get("device", "").strip()

                hour_start = event_time.replace(
                    minute=0,
                    second=0,
                    microsecond=0
                )

                bucket_id = (
                    f"{device_id}|{hour_start.isoformat()}"
                )

                sensor_reading = {
                    "timestamp": event_time
                }

                for field in SENSOR_FIELDS:
                    sensor_reading[field] = convert_number(
                        row.get(field)
                    )

                sensor_reading["label"] = (
                    row.get("label", "").strip()
                )

                sensor_reading["attack_type"] = (
                    row.get("attack_type", "").strip()
                )

                operation = UpdateOne(
                    {"_id": bucket_id},
                    {
                        "$setOnInsert": {
                            "metadata": {
                                "device_id": device_id,
                                "device": device_name,
                                "hour": hour_start
                            }
                        },
                        "$push": {
                            "data": sensor_reading
                        },
                        "$inc": {
                            "control.count": 1
                        },
                        "$min": {
                            "control.min_timestamp": event_time
                        },
                        "$max": {
                            "control.max_timestamp": event_time
                        }
                    },
                    upsert=True
                )

                operations.append(operation)
                valid_rows += 1

                if len(operations) >= BATCH_SIZE:

                    await collection.bulk_write(
                        operations,
                        ordered=False
                    )

                    operations.clear()

                    print(
                        f"Processed {valid_rows} valid readings..."
                    )

        # Write the remaining operations.
        if operations:

            await collection.bulk_write(
                operations,
                ordered=False
            )

        # Create indexes.
        await collection.create_index(
            [("metadata.device_id", 1)]
        )

        await collection.create_index(
            [("metadata.hour", 1)]
        )

        await collection.create_index(
            [
                ("metadata.device_id", 1),
                ("metadata.hour", 1)
            ]
        )

        await collection.create_index(
            [("data.label", 1)]
        )

        await collection.create_index(
            [("data.attack_type", 1)]
        )

        # Calculate total readings stored in buckets.
        cursor = await collection.aggregate([
    {
        "$group": {
            "_id": None,
            "total_readings": {
                "$sum": "$control.count"
            },
            "total_buckets": {
                "$sum": 1
            }
        }
    }
])

        result = await cursor.to_list(length=1)

        print("\n========== INGESTION SUMMARY ==========")
        print("Total CSV rows:", total_rows)
        print("Valid readings:", valid_rows)
        print("Skipped rows:", skipped_rows)

        if result:
            print(
                "Total readings in MongoDB:",
                result[0]["total_readings"]
            )

            print(
                "Total hourly buckets:",
                result[0]["total_buckets"]
            )

        print("\nIndexes created successfully.")
        print("IoT telemetry ingestion completed.")

    finally:
        await client.close()


if __name__ == "__main__":
    asyncio.run(main())