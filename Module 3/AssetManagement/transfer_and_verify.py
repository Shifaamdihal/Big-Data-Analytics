from pymongo import MongoClient, ReturnDocument
from datetime import datetime, timezone
from uuid import uuid4
import hashlib
import json

# MongoDB connection
MONGO_URI = "mongodb://localhost:27017/?replicaSet=rs0"
DATABASE_NAME = "AssetManagementDB"

# Transfer configuration
SOURCE_PORTFOLIO = "P001"
TARGET_PORTFOLIO = "P002"
TRANSFER_AMOUNT = 500
CURRENCY = "INR"


def normalize(value):
    """Convert MongoDB values into deterministic JSON-compatible values."""

    if isinstance(value, datetime):
        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)
        else:
            value = value.astimezone(timezone.utc)

        return value.isoformat(timespec="milliseconds")

    if isinstance(value, dict):
        return {
            key: normalize(val)
            for key, val in sorted(value.items())
        }

    if isinstance(value, list):
        return [normalize(item) for item in value]

    return value


def calculate_hash(record):
    """Generate a SHA-256 hash for a ledger record."""

    content = json.dumps(
        normalize(record),
        sort_keys=True,
        separators=(",", ":")
    )

    return hashlib.sha256(content.encode("utf-8")).hexdigest()


def transfer_funds(amount):
    """Transfer funds using a MongoDB ACID transaction."""

    transaction_id = str(uuid4())

    client = MongoClient(
        MONGO_URI,
        serverSelectionTimeoutMS=10000
    )

    try:
        db = client[DATABASE_NAME]

        def transaction_body(session):

            # Fetch source and target portfolios
            source = db.portfolios.find_one(
                {"portfolio_id": SOURCE_PORTFOLIO},
                session=session
            )

            target = db.portfolios.find_one(
                {"portfolio_id": TARGET_PORTFOLIO},
                session=session
            )

            if source is None or target is None:
                raise ValueError("Source or target portfolio not found.")

            # Compliance validation
            if source["status"] != "ACTIVE" or target["status"] != "ACTIVE":
                raise ValueError("Both portfolios must be ACTIVE.")

            if (
                source["kyc_status"] != "VERIFIED"
                or target["kyc_status"] != "VERIFIED"
            ):
                raise ValueError("Both clients must have VERIFIED KYC.")

            if source["currency"] != target["currency"]:
                raise ValueError("Portfolio currencies do not match.")

            if source["currency"] != CURRENCY:
                raise ValueError("Unsupported transfer currency.")

            if amount <= 0:
                raise ValueError("Transfer amount must be positive.")

            # Debit source portfolio
            debit = db.portfolios.update_one(
                {
                    "portfolio_id": SOURCE_PORTFOLIO,
                    "cash_balance": {"$gte": amount},
                    "status": "ACTIVE",
                    "kyc_status": "VERIFIED"
                },
                {
                    "$inc": {"cash_balance": -amount}
                },
                session=session
            )

            if debit.modified_count != 1:
                raise ValueError("Insufficient source balance.")

            # Credit target portfolio
            credit = db.portfolios.update_one(
                {
                    "portfolio_id": TARGET_PORTFOLIO,
                    "status": "ACTIVE",
                    "kyc_status": "VERIFIED"
                },
                {
                    "$inc": {"cash_balance": amount}
                },
                session=session
            )

            if credit.modified_count != 1:
                raise ValueError("Target portfolio update failed.")

            # Increment ledger sequence inside the transaction
            previous_state = db.ledger_state.find_one_and_update(
                {"_id": "main"},
                {"$inc": {"sequence": 1}},
                return_document=ReturnDocument.BEFORE,
                session=session
            )

            if previous_state is None:
                raise ValueError("Ledger state not initialised.")

            sequence = previous_state["sequence"] + 1
            previous_hash = previous_state["last_hash"]

            # Create the ledger entry
            now = datetime.now(timezone.utc)
            now = now.replace(
                microsecond=(now.microsecond // 1000) * 1000
            )

            ledger_record = {
                "transaction_id": transaction_id,
                "sequence": sequence,
                "source": SOURCE_PORTFOLIO,
                "target": TARGET_PORTFOLIO,
                "amount": amount,
                "currency": CURRENCY,
                "compliance": {
                    "source_kyc": source["kyc_status"],
                    "target_kyc": target["kyc_status"],
                    "source_status": source["status"],
                    "target_status": target["status"]
                },
                "created_at": now,
                "previous_hash": previous_hash
            }

            ledger_record["entry_hash"] = calculate_hash(
                ledger_record
            )

            db.ledger_logs.insert_one(
                ledger_record,
                session=session
            )

            # Update the latest ledger hash
            db.ledger_state.update_one(
                {"_id": "main"},
                {
                    "$set": {
                        "last_hash": ledger_record["entry_hash"]
                    }
                },
                session=session
            )

            return ledger_record

        # Execute the complete operation atomically
        with client.start_session() as session:
            result = session.with_transaction(transaction_body)

        print("\n========== TRANSFER RESULT ==========")
        print("TRANSFER COMMITTED")
        print("Transaction ID:", result["transaction_id"])
        print("Sequence:", result["sequence"])
        print("Amount:", result["amount"], result["currency"])
        print("Source:", result["source"])
        print("Target:", result["target"])
        print("SHA-256:", result["entry_hash"])

        return True

    finally:
        client.close()


def verify_ledger():
    """Verify ledger sequence and SHA-256 hash chain."""

    client = MongoClient(
        MONGO_URI,
        serverSelectionTimeoutMS=10000
    )

    try:
        db = client[DATABASE_NAME]

        records = list(
            db.ledger_logs.find().sort("sequence", 1)
        )

        expected_sequence = 1
        previous_hash = "GENESIS"
        valid = True

        for record in records:

            stored_hash = record["entry_hash"]

            # Remove MongoDB ID and stored hash before recalculation
            record.pop("_id", None)
            record.pop("entry_hash", None)

            if record["sequence"] != expected_sequence:
                valid = False
                print("FAIL: Incorrect ledger sequence.")
                break

            if record["previous_hash"] != previous_hash:
                valid = False
                print("FAIL: Previous hash link mismatch.")
                break

            calculated_hash = calculate_hash(record)

            if calculated_hash != stored_hash:
                valid = False
                print("FAIL: SHA-256 hash mismatch.")
                break

            previous_hash = stored_hash
            expected_sequence += 1

        state = db.ledger_state.find_one({"_id": "main"})

        if state is None:
            valid = False
        elif state["sequence"] != len(records):
            valid = False
        elif state["last_hash"] != previous_hash:
            valid = False

        print("\n========== LEDGER VERIFICATION ==========")

        if valid:
            print("PASS: Ledger sequence verified.")
            print("PASS: Previous hash links verified.")
            print("PASS: SHA-256 hash chain verified.")
        else:
            print("FAIL: Ledger integrity verification failed.")

        return valid

    finally:
        client.close()


if __name__ == "__main__":

    try:
        transfer_funds(TRANSFER_AMOUNT)

    except Exception as error:
        print("\nTRANSFER REJECTED:", error)

    verify_ledger()