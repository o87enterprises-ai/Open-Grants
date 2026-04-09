#!/usr/bin/env python3
"""
Grants.gov API Scraper - Fetches federal grant opportunities
"""

import requests
import json
import time
from datetime import datetime, timedelta
from pathlib import Path
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

class GrantsGovScraper:
    def __init__(self):
        self.base_url = "https://api.grants.gov/v2/opportunities"
        self.grants_dir = Path(__file__).parent.parent.parent / "data" / "grants"
        self.grants_dir.mkdir(parents=True, exist_ok=True)
        
    def fetch_grants(self, keywords=None, max_results=50):
        """Fetch grants from Grants.gov API"""
        print(f"[Grants.gov] Fetching grants...")
        
        params = {
            "startRecord": 0,
            "numRecords": max_results,
            "sortBy": "openDate|desc"
        }
        
        if keywords:
            params["keyword"] = ",".join(keywords)
        
        try:
            response = requests.get(self.base_url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            grants = []
            for opp in data.get("opportunities", []):
                grant = {
                    "source": "grants.gov",
                    "id": opp.get("opportunityId"),
                    "title": opp.get("opportunityTitle"),
                    "description": opp.get("description"),
                    "agency": opp.get("agencyName"),
                    "deadline": opp.get("closeDate"),
                    "posted_date": opp.get("openDate"),
                    "funding_amount": opp.get("estimatedTotalProgramFunding"),
                    "award_ceiling": opp.get("awardCeiling"),
                    "award_floor": opp.get("awardFloor"),
                    "eligibility": opp.get("applicantEligibilityDescription"),
                    "url": f"https://www.grants.gov/web/grants/view-opportunity.html?oppId={opp.get('opportunityId')}",
                    "categories": opp.get("categoryOfFundingActivity", "").split(", ") if opp.get("categoryOfFundingActivity") else [],
                    "raw_data": opp
                }
                grants.append(grant)
            
            print(f"[Grants.gov] Found {len(grants)} grants")
            return grants
            
        except requests.exceptions.RequestException as e:
            print(f"[Grants.gov] HTTP Error: {e}")
            return []
        except json.JSONDecodeError as e:
            print(f"[Grants.gov] JSON Error: {e}")
            return []
        except Exception as e:
            print(f"[Grants.gov] Error: {e}")
            return []
    
    def save_grants(self, grants, filename=None):
        """Save grants to JSON file"""
        if not filename:
            filename = f"grants_{datetime.now().strftime('%Y%m%d')}.json"
        
        filepath = self.grants_dir / filename
        with open(filepath, 'w') as f:
            json.dump(grants, f, indent=2)
        
        print(f"[Grants.gov] Saved to {filepath}")
        return filepath

if __name__ == "__main__":
    scraper = GrantsGovScraper()
    grants = scraper.fetch_grants()
    if grants:
        scraper.save_grants(grants)
    else:
        print("No grants fetched - API may require authentication or be unavailable")
