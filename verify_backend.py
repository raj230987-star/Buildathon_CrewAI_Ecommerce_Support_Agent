
import os
import subprocess
from pathlib import Path

import pandas as pd
import requests
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

BASE_URL = os.getenv(
    "API_BASE_URL",
    "http://127.0.0.1:8000"
).rstrip("/")

results = []


def check(name, condition):

    passed = bool(condition)

    results.append((name, passed))

    print(
        f"[{'PASS' if passed else 'FAIL'}] {name}"
    )


def git_ignored(filename):

    result = subprocess.run(
        ["git", "check-ignore", "-q", filename],
        cwd=BASE_DIR,
        capture_output=True
    )

    return result.returncode == 0


print("=" * 75)
print("SHOPSPHERE - FINAL BACKEND READINESS VERIFICATION")
print("=" * 75)


# SECTION 1: Server and API verification

print("\nSECTION 1 - SERVER AND API")
print("-" * 75)

try:

    root = requests.get(
        f"{BASE_URL}/",
        timeout=15
    )

    health = requests.get(
        f"{BASE_URL}/health",
        timeout=15
    )

    docs = requests.get(
        f"{BASE_URL}/docs",
        timeout=15
    )

    schema = requests.get(
        f"{BASE_URL}/openapi.json",
        timeout=15
    )

    check(
        "Backend Server Connectivity",
        root.status_code == 200
    )

    check(
        "API Health Status",
        health.status_code == 200
        and health.json().get("status") == "healthy"
    )

    check(
        "Swagger UI Available",
        docs.status_code == 200
    )

    paths = schema.json().get("paths", {})

    methods = {
        "get", "post", "put", "patch",
        "delete", "head", "options", "trace"
    }

    operations = {
        (method.upper(), path)
        for path, details in paths.items()
        for method in details
        if method.lower() in methods
    }

    expected_operations = {
        ("GET", "/"),
        ("GET", "/health"),
        ("POST", "/chat"),
        ("GET", "/products"),
        ("GET", "/customers/{customer_id}"),
        ("GET", "/orders"),
        ("GET", "/cart"),
        ("POST", "/cart"),
        ("POST", "/faq/search"),
        ("GET", "/tickets"),
        ("POST", "/tickets"),
        ("POST", "/escalate"),
        ("GET", "/returns"),
        ("POST", "/returns"),
        ("POST", "/transcribe")
    }

    check(
        "All 15 API Operations Available",
        operations == expected_operations
    )

    print("Registered API Operations:", len(operations))

    check(
        "Server Email Mode Is Dry Run",
        health.json().get("email_mode") == "dry_run"
    )

except Exception as error:

    check("Server Verification", False)

    print("Error:", type(error).__name__)


# SECTION 2: Environment configuration

print("\nSECTION 2 - ENVIRONMENT CONFIGURATION")
print("-" * 75)

check(
    "Environment File Available",
    (BASE_DIR / ".env").is_file()
)

check(
    "OpenAI API Key Configured",
    bool(os.getenv("OPENAI_API_KEY"))
)

check(
    "OpenAI Model Configured",
    os.getenv("OPENAI_MODEL") == "gpt-4o-mini"
)

check(
    "Embedding Model Configured",
    os.getenv("EMBEDDING_MODEL")
    == "text-embedding-3-small"
)

check(
    "Whisper Transcription Model Configured",
    os.getenv("TRANSCRIPTION_MODEL") == "whisper-1"
)

check(
    "Local Email Mode Is Dry Run",
    os.getenv("EMAIL_MODE") == "dry_run"
)

check(
    "Gmail Configuration Available",
    all(
        bool(os.getenv(key))
        for key in [
            "GMAIL_SENDER",
            "GMAIL_APP_PASSWORD",
            "SUPPORT_EMAIL"
        ]
    )
)


# SECTION 3: FAISS knowledge base

print("\nSECTION 3 - FAISS KNOWLEDGE BASE")
print("-" * 75)

check(
    "FAISS Vector Index Available",
    (BASE_DIR / "data/faiss/index.faiss").is_file()
)

check(
    "FAISS Metadata Available",
    (BASE_DIR / "data/faiss/index.pkl").is_file()
)

faq_files = list(
    (BASE_DIR / "data/faq_docs").glob("*.md")
)

check(
    "All 10 FAQ Documents Available",
    len(faq_files) == 10
)


# SECTION 4: Automated test scripts

print("\nSECTION 4 - AUTOMATED TEST SCRIPTS")
print("-" * 75)

test_files = [
    "test_api_readonly.py",
    "test_api_errors.py",
    "test_database_integrity.py",
    "test_api_multi_agent.py"
]

for filename in test_files:

    check(
        f"Available: {filename}",
        (BASE_DIR / filename).is_file()
    )


# SECTION 5: Database consistency

print("\nSECTION 5 - DATABASE CONSISTENCY")
print("-" * 75)

expected_counts = {
    "customers.xlsx": 10,
    "products.xlsx": 20,
    "orders.xlsx": 15,
    "carts.xlsx": 4,
    "tickets.xlsx": 5,
    "returns.xlsx": 3
}

total_records = 0

for filename, expected in expected_counts.items():

    try:

        df = pd.read_excel(
            BASE_DIR / "data" / filename
        )

        total_records += len(df)

        check(
            f"{filename}: {len(df)} Records",
            len(df) == expected
        )

    except Exception as error:

        check(f"Read {filename}", False)

        print("Error:", type(error).__name__)

check(
    "Total Database Records: 57",
    total_records == 57
)


# SECTION 6: GitHub protection

print("\nSECTION 6 - GITHUB PROTECTION")
print("-" * 75)

check(
    "Gitignore File Available",
    (BASE_DIR / ".gitignore").is_file()
)

check(
    "Environment Example Available",
    (BASE_DIR / ".env.example").is_file()
)

check(
    "Requirements File Available",
    (BASE_DIR / "requirements.txt").is_file()
)

protected_files = [
    ".env",
    "assets/audio/sample_customer_query.m4a",
    "data/faiss/index.pkl",
    "data/carts.xlsx",
    "data/tickets.xlsx",
    "data/returns.xlsx"
]

for filename in protected_files:

    check(
        f"Git Protected: {filename}",
        git_ignored(filename)
    )


# Verify temporary audio file cleanup

temporary_files = [
    "invalid_audio.txt",
    "empty_audio.wav",
    "oversized_audio.wav",
    "corrupted_audio.wav"
]

check(
    "Temporary Audio Test Files Removed",
    all(
        not (
            BASE_DIR / "assets/audio" / filename
        ).exists()
        for filename in temporary_files
    )
)


# FINAL SUMMARY

total = len(results)

passed = sum(
    1 for _, status in results if status
)

failed = total - passed

success_rate = passed / total * 100

print("\n" + "=" * 75)
print("FINAL BACKEND READINESS SUMMARY")
print("=" * 75)

print("Total Verification Checks:", total)
print("Passed Checks:", passed)
print("Failed Checks:", failed)
print(f"Success Rate: {success_rate:.2f}%")

if failed == 0:

    print("RESULT: BACKEND READY FOR FRONTEND DEVELOPMENT")

else:

    print("RESULT: BACKEND REQUIRES ATTENTION")

print("=" * 75)

raise SystemExit(0 if failed == 0 else 1)
