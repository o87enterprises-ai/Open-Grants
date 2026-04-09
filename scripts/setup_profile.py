#!/usr/bin/env python3
"""
Initial Demographics & Eligibility Profile Setup
Run once to establish user profile for grant matching
"""

import json
import os
import sys
from datetime import datetime
from pathlib import Path

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def setup_profile():
    """Interactive profile setup for grant eligibility"""
    
    print("\n" + "="*60)
    print("GRANT HUNTER - INITIAL PROFILE SETUP")
    print("="*60)
    print("\nThis information will be used to match you with compatible grants.")
    print("Your data is stored locally and never shared.\n")
    
    profile = {}
    
    # Basic Information
    print("--- BASIC INFORMATION ---")
    profile["full_name"] = input("Full Name: ").strip()
    profile["email"] = input("Email Address: ").strip()
    profile["phone"] = input("Phone Number: ").strip()
    profile["organization"] = input("Organization Name (if applicable): ").strip() or None
    
    # Applicant Type
    print("\n--- APPLICANT TYPE ---")
    print("Select one:")
    print("  1. Individual")
    print("  2. Non-profit Organization")
    print("  3. Small Business (1-50 employees)")
    print("  4. Medium Business (51-500 employees)")
    print("  5. Educational Institution")
    print("  6. Research Institution")
    print("  7. Other")
    
    type_choice = input("Choice (1-7): ").strip()
    type_map = {"1": "individual", "2": "nonprofit", "3": "small_business", 
                "4": "medium_business", "5": "education", "6": "research", "7": "other"}
    profile["applicant_type"] = type_map.get(type_choice, "individual")
    
    if profile["applicant_type"] == "other":
        profile["applicant_type_custom"] = input("Please specify: ").strip()
    
    # Demographics
    print("\n--- DEMOGRAPHICS ---")
    profile["country"] = input("Country: ").strip()
    profile["state_region"] = input("State/Region (if applicable): ").strip() or None
    profile["city"] = input("City: ").strip() or None
    
    # For individuals
    if profile["applicant_type"] == "individual":
        profile["age_group"] = input("Age Group (e.g., 18-25, 26-35, 36-50, 50+): ").strip() or None
        profile["gender"] = input("Gender (optional): ").strip() or None
        profile["ethnicity"] = input("Ethnicity (optional): ").strip() or None
        profile["disability_status"] = input("Do you identify as having a disability? (yes/no): ").strip().lower() == "yes"
        profile["veteran_status"] = input("Are you a military veteran? (yes/no): ").strip().lower() == "yes"
    
    # For organizations
    else:
        profile["tax_id_ein"] = input("Tax ID/EIN (if applicable): ").strip() or None
        profile["year_founded"] = input("Year Founded: ").strip() or None
        profile["mission_statement"] = input("Brief Mission Statement: ").strip() or None
    
    # Areas of Interest
    print("\n--- AREAS OF INTEREST ---")
    print("Enter areas of interest/project focus (comma-separated)")
    print("Examples: education, technology, arts, healthcare, environment, social justice, research")
    interests = input("Areas: ").strip()
    profile["areas_of_interest"] = [i.strip().lower() for i in interests.split(",")] if interests else []
    
    # Funding Needs
    print("\n--- FUNDING NEEDS ---")
    profile["min_funding"] = input("Minimum funding needed ($): ").strip() or "0"
    profile["max_funding"] = input("Maximum funding needed ($): ").strip() or "999999999"
    
    # Past Success
    print("\n--- PAST GRANT EXPERIENCE ---")
    profile["previous_grants_awarded"] = input("Number of previous grants awarded: ").strip() or "0"
    profile["total_funding_received"] = input("Total funding received previously ($): ").strip() or "0"
    
    # Project Description
    print("\n--- PROJECT DESCRIPTION ---")
    print("Please describe your project or initiative in 2-3 sentences:")
    profile["project_description"] = input("> ").strip()
    
    print("\n--- KEYWORDS FOR SEARCH ---")
    print("Enter 5-10 keywords that describe your work (comma-separated):")
    keywords_input = input("> ").strip()
    profile["keywords"] = [k.strip().lower() for k in keywords_input.split(",")] if keywords_input else []
    
    # Save profile
    profile_path = Path(__file__).parent.parent / "data" / "profiles" / "user_profile.json"
    profile_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(profile_path, 'w') as f:
        json.dump(profile, f, indent=2)
    
    print("\n" + "="*60)
    print(f"✅ PROFILE SAVED to: {profile_path}")
    print("="*60)
    print("\nYou can update this profile anytime by editing the JSON file.")
    print("Run this script again to reconfigure.")
    
    return profile

if __name__ == "__main__":
    setup_profile()
