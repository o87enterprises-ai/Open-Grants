#!/usr/bin/env python3
"""
Master Scraper - Runs all grant scrapers and combines results
"""

import json
import sys
import os
from pathlib import Path
from datetime import datetime
import argparse

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from scrapers.grants_gov_scraper import GrantsGovScraper
from scrapers.foundation_scraper import FoundationScraper

def load_profile():
    """Load user profile for keyword targeting"""
    profile_path = Path(__file__).parent.parent.parent / "data" / "profiles" / "user_profile.json"
    
    if not profile_path.exists():
        print("⚠️  No profile found. Please run setup_profile.py first.")
        return None
    
    with open(profile_path, 'r') as f:
        return json.load(f)

def combine_grants(all_grants):
    """Combine and deduplicate grants"""
    seen_ids = set()
    unique_grants = []
    
    for grant in all_grants:
        grant_id = f"{grant['source']}_{grant['id']}"
        if grant_id not in seen_ids:
            seen_ids.add(grant_id)
            unique_grants.append(grant)
    
    return unique_grants

def run_all_scrapers(keywords=None, max_per_source=30):
    """Run all configured scrapers"""
    print("\n" + "="*60)
    print("GRANT HUNTER - RUNNING ALL SCRAPERS")
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60 + "\n")
    
    all_grants = []
    
    # Run Grants.gov scraper
    try:
        grants_gov = GrantsGovScraper()
        gov_grants = grants_gov.fetch_grants(keywords=keywords, max_results=max_per_source)
        if gov_grants:
            grants_gov.save_grants(gov_grants)
            all_grants.extend(gov_grants)
        else:
            print("[Grants.gov] No grants returned - API may require authentication")
    except ImportError as e:
        print(f"❌ Grants.gov scraper import failed (missing dependency): {e}")
    except Exception as e:
        print(f"❌ Grants.gov scraper failed: {e}")
    
    # Run Foundation scraper
    try:
        foundation = FoundationScraper()
        found_grants = foundation.fetch_grants(keywords=keywords, max_results=max_per_source)
        if found_grants:
            foundation.save_grants(found_grants)
            all_grants.extend(found_grants)
    except Exception as e:
        print(f"❌ Foundation scraper failed: {e}")
    
    # Combine all grants
    combined = combine_grants(all_grants)
    
    # Save combined file
    combined_path = Path(__file__).parent.parent.parent / "data" / "grants" / f"all_grants_{datetime.now().strftime('%Y%m%d')}.json"
    with open(combined_path, 'w') as f:
        json.dump(combined, f, indent=2)
    
    print(f"\n✅ TOTAL GRANTS COLLECTED: {len(combined)}")
    print(f"✅ Combined file saved to: {combined_path}")
    
    return combined

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Run all grant scrapers')
    parser.add_argument('--keywords', nargs='+', help='Keywords to filter grants')
    parser.add_argument('--max', type=int, default=30, help='Max grants per source')
    
    args = parser.parse_args()
    
    # Load profile for keywords if not provided
    if not args.keywords:
        profile = load_profile()
        if profile and profile.get('keywords'):
            args.keywords = profile['keywords']
    
    run_all_scrapers(keywords=args.keywords, max_per_source=args.max)
