#!/usr/bin/env python3
"""
Status Dashboard - Shows current grant hunting status
"""

import json
from pathlib import Path
from datetime import datetime, timedelta
import os

def get_latest_file(directory, pattern):
    """Get the most recent file matching pattern"""
    dir_path = Path(__file__).parent / directory
    if not dir_path.exists():
        return None
    files = list(dir_path.glob(pattern))
    if not files:
        return None
    return max(files, key=lambda p: p.stat().st_mtime)

def main():
    print("\n" + "="*60)
    print("📊 GRANT HUNTER STATUS DASHBOARD")
    print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60)
    
    # Profile status
    profile_path = Path(__file__).parent / "data" / "profiles" / "user_profile.json"
    if profile_path.exists():
        with open(profile_path) as f:
            profile = json.load(f)
        print(f"\n✅ Profile: {profile.get('full_name', 'Unknown')} ({profile.get('applicant_type', 'Unknown')})")
        print(f"   Email: {profile.get('email', 'N/A')}")
        print(f"   Areas: {', '.join(profile.get('areas_of_interest', []))}")
    else:
        print("\n❌ No profile found. Run --setup first.")
    
    # Recent grants
    latest_grants = get_latest_file("data/grants", "all_grants_*.json")
    if latest_grants:
        with open(latest_grants) as f:
            grants = json.load(f)
        print(f"\n📡 Latest Grants: {len(grants)} opportunities")
        print(f"   File: {latest_grants.name}")
        print(f"   Date: {datetime.fromtimestamp(latest_grants.stat().st_mtime).strftime('%Y-%m-%d %H:%M')}")
    else:
        print("\n⚠️ No grants collected yet. Run: --step scrape")
    
    # Top grants
    top_grants_file = get_latest_file("data/drafts", "top_grants_*.json")
    if top_grants_file:
        with open(top_grants_file) as f:
            top_data = json.load(f)
        print(f"\n🏆 Top Grants:")
        for i, grant in enumerate(top_data.get('top_grants', [])[:3], 1):
            title = grant['title'][:50] + "..." if len(grant['title']) > 50 else grant['title']
            print(f"   {i}. {title}")
            print(f"      Score: {grant['match_score']:.1f}/100 | Deadline: {grant.get('deadline', 'Unknown')}")
    else:
        print("\n⚠️ No grants scored yet. Run: --step match")
    
    # Selected grant
    selected_path = Path(__file__).parent / "data" / "drafts" / "selected_grant.json"
    if selected_path.exists():
        with open(selected_path) as f:
            selected = json.load(f)
        grant = selected.get('selected_grant', {})
        print(f"\n🎯 Selected for Proposal:")
        print(f"   {grant.get('title', 'Unknown')[:60]}")
        print(f"   Agency: {grant.get('agency', 'Unknown')}")
    
    # Proposals
    proposals = list((Path(__file__).parent / "data" / "drafts").glob("proposal_*.txt"))
    if proposals:
        latest_proposal = max(proposals, key=lambda p: p.stat().st_mtime)
        print(f"\n📝 Latest Proposal: {latest_proposal.name}")
        print(f"   Created: {datetime.fromtimestamp(latest_proposal.stat().st_mtime).strftime('%Y-%m-%d %H:%M')}")
    else:
        print("\n⚠️ No proposals drafted yet. Run: --step draft")
    
    # Approved proposal
    approval_file = Path(__file__).parent / "data" / "drafts" / "approved_proposal.json"
    if approval_file.exists():
        with open(approval_file) as f:
            approval = json.load(f)
        print(f"\n✅ Approved Proposal:")
        print(f"   Status: Ready for submission")
        print(f"   Approved: {approval.get('approved_date', 'Unknown')}")
    else:
        print("\n⏳ No approved proposals waiting for submission")
    
    # Submissions
    submissions = list((Path(__file__).parent / "data" / "submissions").glob("final_submission_*.json"))
    if submissions:
        latest_submission = max(submissions, key=lambda p: p.stat().st_mtime)
        with open(latest_submission) as f:
            sub_data = json.load(f)
        print(f"\n📤 Latest Submission: {latest_submission.name}")
        print(f"   Grant: {sub_data.get('grant', {}).get('title', 'Unknown')[:50]}")
        print(f"   Date: {datetime.fromtimestamp(latest_submission.stat().st_mtime).strftime('%Y-%m-%d %H:%M')}")
        print(f"   Total Submissions: {len(submissions)}")
    else:
        print("\n⏳ No submissions yet")
    
    # Log files
    log_files = list((Path(__file__).parent / "logs").glob("grant_hunter_*.log"))
    if log_files:
        latest_log = max(log_files, key=lambda p: p.stat().st_mtime)
        print(f"\n📋 Latest Log: {latest_log.name}")
        print(f"   Size: {latest_log.stat().st_size} bytes")
    
    print("\n" + "="*60)
    print("\nQuick Commands:")
    print("  python3 run_daily_grant_hunter.py --setup   - Initial profile setup")
    print("  python3 run_daily_grant_hunter.py --run     - Run full workflow")
    print("  python3 run_daily_grant_hunter.py --silent  - Run automated daily scan")
    print("  python3 run_daily_grant_hunter.py --step scrape  - Scrape grants only")
    print("  python3 run_daily_grant_hunter.py --step match   - Match grants only")
    print("  python3 run_daily_grant_hunter.py --step draft   - Draft proposal only")
    print("  python3 run_daily_grant_hunter.py --step submit  - Submit approved proposal")
    print("="*60)

if __name__ == "__main__":
    main()
