
import random
import secrets
import hashlib
import tomllib
from pathlib import Path
from supabase import create_client

# 14 family members
NAMES = [
    "Nath",
    "Marion",
    "Jesse",
    "Joshua",
    "David",
    "Heritage",
    "Jibola",
    "Faidat",
    "Iteoluwa",
    "Mummy Jibola",
    "Mrs. Jegede",
    "Mummy Lilian",
    "Uncle clement",
    "Big mummy"
]

def hash_code(code):
    return hashlib.sha256(code.encode()).hexdigest()

# Read credentials from secrets.toml
secrets_path = Path(".streamlit/secrets.toml")

with open(secrets_path, "rb") as file:
    config = tomllib.load(file)

supabase = create_client(
    config["SUPABASE_URL"],
    config["SUPABASE_KEY"]
)

# Check whether a draw already exists
existing = (
    supabase.table("gift_exchange")
    .select("participant")
    .limit(1)
    .execute()
)

if existing.data:
    print("A gift exchange draw already exists.")
    print("No new assignments have been created.")
    raise SystemExit

# Generate a random assignment with no self-draws
recipients = NAMES.copy()

while True:
    random.shuffle(recipients)

    if all(
        person != recipient
        for person, recipient in zip(NAMES, recipients)
    ):
        break

# Generate individual secret codes
codes = {}
records = []

for person, recipient in zip(NAMES, recipients):

    code = secrets.token_urlsafe(9)

    codes[person] = code

    records.append({
        "participant": person,
        "recipient": recipient,
        "secret_code_hash": hash_code(code)
    })

# Save all assignments in Supabase
try:
    supabase.table("gift_exchange").insert(records).execute()

    print("\n🎄 CHRISTMAS GIFT EXCHANGE SUCCESSFULLY CREATED!")
    print("=" * 45)
    print("SAVE THESE CODES AND SEND THEM PRIVATELY.")
    print("=" * 45)

    for name, code in codes.items():
        print(f"{name}: {code}")

    print("\n🎁 All 14 assignments have been saved!")

except Exception as error:
    print("Could not save the draw.")
    print("Check your Supabase connection and database.")
    print("Error:", error)
