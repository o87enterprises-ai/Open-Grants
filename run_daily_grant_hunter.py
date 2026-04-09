#!/usr/bin/env python3
"""
GRANT HUNTER - Daily Orchestration Script
Run this daily to find, draft, and submit grants automatically
"""

import sys
import os
import subprocess
from pathlib import Path
from datetime import datetime
import json

# Add scripts to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def log(message):
    """Print with timestamp"""
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    print(f"[{timestamp}] {message}")
    
    # Also write to log file
    log_dir = Path(__file__).parent / "logs"
    log_dir.mkdir(exist_ok=True)
    log_file = log_dir / f"grant_hunter_{datetime.now().strftime('%Y%m%d')}.log"
    
    with open(log_file, 'a') as f:
        f.write(f"[{timestamp}] {message}\n")

def run_script(script_name, capture_output=True):
    """Run a Python script and return success status"""
    script_path = Path(__file__).parent / "scripts" / script_name
    
    if not script_path.exists():
        log(f"❌ Script not found: {script_path}")
        return False
    
    try:
        result = subprocess.run(
            [sys.executable, str(script_path)],
            capture_output=capture_output,
            text=True,
            timeout=300  # 5 minute timeout
        )
        
        if result.returncode == 0:
            log(f"✅ Success: {script_name}")
            if result.stdout and capture_output:
                # Print last 500 chars of output
                output = result.stdout[-500:] if len(result.stdout) > 500 else result.stdout
                log(f"   Output: {output}")
            return True
        else:
            log(f"❌ Failed: {script_name}")
            if result.stderr and capture_output:
                error = result.stderr[-500:] if len(result.stderr) > 500 else result.stderr
                log(f"   Error: {error}")
            return False
            
    except subprocess.TimeoutExpired:
        log(f"⏰ Timeout: {script_name}")
        return False
    except Exception as e:
        log(f"💥 Exception running {script_name}: {e}")
        return False

def check_profile_exists():
    """Check if user profile exists"""
    profile_path = Path(__file__).parent / "data" / "profiles" / "user_profile.json"
    return profile_path.exists()

def setup_profile():
    """Run initial profile setup"""
    log("First-time setup: Running profile configuration...")
    return run_script("setup_profile.py", capture_output=False)

def run_full_workflow():
    """Execute complete grant hunting workflow"""
    log("="*60)
    log("🚀 STARTING GRANT HUNTER DAILY WORKFLOW")
    log("="*60)
    
    # Step 1: Scrape grants
    log("\n📡 STEP 1: Scraping grant opportunities...")
    if not run_script("scrapers/run_all_scrapers.py", capture_output=False):
        log("⚠️ Grant scraping failed. Continuing with existing data?")
        response = input("Continue with existing data? (y/n): ")
        if response.lower() != 'y':
            return False
    
    # Step 2: Match and select top grants
    log("\n🎯 STEP 2: Matching grants to profile...")
    if not run_script("processors/grant_matcher.py", capture_output=False):
        log("❌ Grant matching failed. Cannot proceed.")
        return False
    
    # Step 3: Draft proposal
    log("\n✍️ STEP 3: Drafting grant proposal...")
    if not run_script("processors/proposal_drafter.py", capture_output=False):
        log("❌ Proposal drafting failed. Cannot proceed.")
        return False
    
    # Step 4: Check for approval (requires user interaction)
    log("\n✅ STEP 4: Waiting for user approval...")
    approval_file = Path(__file__).parent / "data" / "drafts" / "approved_proposal.json"
    
    if not approval_file.exists():
        log("⚠️ Proposal not yet approved. Please review and approve.")
        log("   Run proposal_drafter.py again after approval.")
        return False
    
    # Step 5: Submit approved proposal
    log("\n📤 STEP 5: Submitting approved proposal...")
    if not run_script("submitters/grant_submitter.py", capture_output=False):
        log("❌ Submission failed.")
        return False
    
    log("\n🎉 GRANT HUNTER WORKFLOW COMPLETE!")
    return True

def run_silent_mode():
    """Run without interactive prompts (for automation)"""
    log("Running in silent/automated mode...")
    
    # Check if we have an approved proposal already
    approval_file = Path(__file__).parent / "data" / "drafts" / "approved_proposal.json"
    
    if approval_file.exists():
        log("Found approved proposal - proceeding to submission")
        run_script("submitters/grant_submitter.py")
    else:
        log("No approved proposal - running discovery and drafting")
        
        # Run scraping and matching
        run_script("scrapers/run_all_scrapers.py")
        run_script("processors/grant_matcher.py")
        
        # Draft but don't wait for approval in silent mode
        log("Drafting proposal (will need manual approval later)")
        run_script("processors/proposal_drafter.py")
        
        log("Daily run complete. Check drafts folder for proposals to approve.")

def schedule_daily_run():
    """Schedule the script to run daily"""
    log("Setting up daily schedule...")
    
    try:
        import schedule
        import time
        
        # Run every day at 8:00 AM
        schedule.every().day.at("08:00").do(run_silent_mode)
        
        log("Daily schedule configured. Press Ctrl+C to stop.")
        
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute
    except ImportError:
        log("❌ 'schedule' package not installed. Install with: pip install schedule")
        log("Alternatively, set up a cron job for automation.")

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Grant Hunter - Automated Grant Discovery and Submission')
    parser.add_argument('--setup', action='store_true', help='Run initial profile setup')
    parser.add_argument('--run', action='store_true', help='Run full workflow once')
    parser.add_argument('--schedule', action='store_true', help='Schedule daily runs')
    parser.add_argument('--silent', action='store_true', help='Run in silent/automated mode')
    parser.add_argument('--step', choices=['scrape', 'match', 'draft', 'submit'], help='Run a specific step')
    
    args = parser.parse_args()
    
    # Check if profile exists
    if not check_profile_exists() and not args.setup:
        log("⚠️ No user profile found. Please run with --setup first.")
        print("\nTo get started, run:")
        print("  python3 run_daily_grant_hunter.py --setup\n")
        sys.exit(1)
    
    if args.setup:
        setup_profile()
    elif args.run:
        run_full_workflow()
    elif args.schedule:
        schedule_daily_run()
    elif args.silent:
        run_silent_mode()
    elif args.step:
        if args.step == 'scrape':
            run_script("scrapers/run_all_scrapers.py", capture_output=False)
        elif args.step == 'match':
            run_script("processors/grant_matcher.py", capture_output=False)
        elif args.step == 'draft':
            run_script("processors/proposal_drafter.py", capture_output=False)
        elif args.step == 'submit':
            run_script("submitters/grant_submitter.py", capture_output=False)
    else:
        # Default: run full workflow with interaction
        run_full_workflow()
