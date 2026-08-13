#!/usr/bin/env python3
"""Test the full screening flow with the fixed validation"""
import requests
import os

BASE_URL = "http://127.0.0.1:8000"

# Step 1: Create screening
print("Step 1: Creating screening...")
screening_response = requests.post(
    f"{BASE_URL}/api/screenings",
    json={
        "job_description": """
        Python Developer – Fresher
        
        Required Skills:
        - Python programming
        - Basic understanding of web frameworks (Django/Flask)
        - SQL and databases
        - Git version control
        - Problem solving skills
        
        Preferred:
        - Experience with REST APIs
        - Knowledge of cloud platforms
        - Good communication skills
        """,
        "screening_name": "Test Screening - Validation Fixed"
    }
)

if screening_response.status_code != 201:
    print(f"✗ Failed to create screening: {screening_response.text}")
    exit(1)

screening_data = screening_response.json()
screening_id = screening_data["screening_id"]
print(f"✓ Created screening: {screening_id}")

# Step 2: Upload and analyze resume
print("\nStep 2: Analyzing resume...")
resume_path = "data/sample_resumes/candidate_strong.txt"

if not os.path.exists(resume_path):
    print(f"✗ Resume file not found: {resume_path}")
    exit(1)

with open(resume_path, 'rb') as f:
    files = {'files': ('candidate_strong.txt', f, 'text/plain')}
    analyze_response = requests.post(
        f"{BASE_URL}/api/screenings/{screening_id}/analyze",
        files=files
    )

if analyze_response.status_code != 200:
    print(f"✗ Analysis failed: {analyze_response.text}")
    exit(1)

print("✓ Analysis completed successfully")

# Step 3: Get results
print("\nStep 3: Fetching results...")
results_response = requests.get(f"{BASE_URL}/api/screenings/{screening_id}")

if results_response.status_code != 200:
    print(f"✗ Failed to get results: {results_response.text}")
    exit(1)

results = results_response.json()
print(f"✓ Retrieved results: {results['total_candidates']} candidates")
print(f"  - Shortlisted: {results['shortlisted_count']}")
if results['candidates_ranked']:
    for candidate in results['candidates_ranked']:
        print(f"  - Rank {candidate['rank']}: {candidate['name']} - Score: {candidate['overall_score']:.1f} - {candidate['recommendation']}")

print("\n✓✓✓ Full flow completed successfully! ✓✓✓")
