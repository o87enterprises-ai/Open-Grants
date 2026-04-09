#!/usr/bin/env python3
"""
Grant Matching Engine - Scores grants against user profile
Selects top 3 most compatible grants
"""

import json
import sys
import os
from pathlib import Path
from datetime import datetime
import re

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

class GrantMatcher:
    def __init__(self):
        self.profile = self.load_profile()
        self.scoring_weights = {
            "eligibility": 25,
            "category_match": 20,
            "keyword_match": 20,
            "funding_match": 15,
            "deadline_urgency": 10,
            "geography": 10
        }
    
    def load_profile(self):
        """Load user profile"""
        profile_path = Path(__file__).parent.parent.parent / "data" / "profiles" / "user_profile.json"
        
        if not profile_path.exists():
            print("❌ No profile found. Run setup_profile.py first.")
            sys.exit(1)
        
        with open(profile_path, 'r') as f:
            return json.load(f)
    
    def calculate_eligibility_score(self, grant):
        """Score based on eligibility match"""
        score = 0
        grant_eligibility = grant.get('eligibility', '').lower()
        applicant_type = self.profile.get('applicant_type', '').lower()
        
        # Check for individual eligibility
        if applicant_type == 'individual':
            if 'individual' in grant_eligibility:
                score = 25
            elif 'any' in grant_eligibility or 'all' in grant_eligibility:
                score = 15
            else:
                score = 5
        # Check for organization eligibility
        elif applicant_type in ['nonprofit', 'small_business', 'medium_business', 'education', 'research']:
            if 'nonprofit' in grant_eligibility and applicant_type in grant_eligibility:
                score = 25
            elif 'nonprofit' in grant_eligibility:
                score = 20
            elif 'business' in grant_eligibility and 'business' in applicant_type:
                score = 20
            elif 'any' in grant_eligibility or 'all' in grant_eligibility:
                score = 15
            else:
                score = 5
        
        return score
    
    def calculate_category_match(self, grant):
        """Score based on category/area match"""
        score = 0
        grant_categories = grant.get('categories', [])
        grant_categories = [c.lower() for c in grant_categories] if grant_categories else []
        
        user_areas = self.profile.get('areas_of_interest', [])
        user_areas = [a.lower() for a in user_areas] if user_areas else []
        
        if not user_areas:
            return 10  # Neutral score if no preferences
        
        matches = 0
        for area in user_areas:
            for category in grant_categories:
                if area in category or category in area:
                    matches += 1
        
        score = min(20, (matches / max(len(user_areas), 1)) * 20)
        return score
    
    def calculate_keyword_match(self, grant):
        """Score based on keyword matching"""
        score = 0
        grant_text = f"{grant.get('title', '')} {grant.get('description', '')}".lower()
        
        user_keywords = self.profile.get('keywords', [])
        user_keywords = [k.lower() for k in user_keywords] if user_keywords else []
        
        if not user_keywords:
            return 10
        
        matches = 0
        for keyword in user_keywords:
            if keyword in grant_text:
                matches += 1
        
        score = min(20, (matches / len(user_keywords)) * 20)
        return score
    
    def calculate_funding_match(self, grant):
        """Score based on funding amount match"""
        try:
            # Parse grant funding
            award_ceiling = grant.get('award_ceiling')
            award_floor = grant.get('award_floor')
            
            if not award_ceiling:
                return 10  # Neutral if unknown
            
            # Convert to int if string
            if isinstance(award_ceiling, str):
                award_ceiling = int(re.sub(r'[^\d]', '', award_ceiling))
            
            if isinstance(award_floor, str):
                award_floor = int(re.sub(r'[^\d]', '', award_floor)) if award_floor else 0
            
            user_min = int(self.profile.get('min_funding', 0))
            user_max = int(self.profile.get('max_funding', 999999999))
            
            # Check if grant fits funding range
            if award_ceiling < user_min:
                return 0  # Too small
            elif award_ceiling <= user_max:
                # Perfect match
                if award_floor and award_floor <= user_max:
                    return 15
                else:
                    return 10
            else:
                # Grant exceeds max but could be used
                return 5
                
        except Exception:
            return 10
    
    def calculate_deadline_urgency(self, grant):
        """Score based on deadline proximity"""
        deadline = grant.get('deadline')
        
        if not deadline:
            return 5
        
        try:
            # Parse deadline
            if 'T' in deadline:
                deadline_date = datetime.fromisoformat(deadline.replace('Z', '+00:00'))
            else:
                deadline_date = datetime.strptime(deadline, "%Y-%m-%d")
            
            days_until = (deadline_date - datetime.now()).days
            
            if days_until < 0:
                return 0  # Expired
            elif days_until <= 7:
                return 10  # Urgent
            elif days_until <= 30:
                return 8
            elif days_until <= 60:
                return 5
            elif days_until <= 90:
                return 3
            else:
                return 1
        except Exception:
            return 5
    
    def calculate_geography_match(self, grant):
        """Score based on geography"""
        # Simple check - would need more sophisticated logic
        user_country = self.profile.get('country', '').lower()
        user_state = self.profile.get('state_region', '').lower() if self.profile.get('state_region') else ''
        
        grant_text = f"{grant.get('title', '')} {grant.get('description', '')} {grant.get('eligibility', '')}".lower()
        
        score = 5  # Base score
        if user_country and user_country in grant_text:
            score = 10
        if user_state and user_state in grant_text:
            score = 10
        
        return score
    
    def score_grant(self, grant):
        """Calculate total score for a grant"""
        scores = {
            "eligibility": self.calculate_eligibility_score(grant),
            "category_match": self.calculate_category_match(grant),
            "keyword_match": self.calculate_keyword_match(grant),
            "funding_match": self.calculate_funding_match(grant),
            "deadline_urgency": self.calculate_deadline_urgency(grant),
            "geography": self.calculate_geography_match(grant)
        }
        
        total = sum(scores.values())
        
        return {
            "total": total,
            "breakdown": scores,
            "max_possible": 100
        }
    
    def find_top_grants(self, grants_file=None, top_n=3):
        """Find top N grants from the collected grants"""
        
        # Load grants
        if grants_file:
            with open(grants_file, 'r') as f:
                grants = json.load(f)
        else:
            # Get most recent grants file
            grants_dir = Path(__file__).parent.parent.parent / "data" / "grants"
            grant_files = list(grants_dir.glob("all_grants_*.json"))
            if not grant_files:
                print("❌ No grant files found. Run scrapers first.")
                return []
            
            latest_file = max(grant_files, key=lambda p: p.stat().st_mtime)
            with open(latest_file, 'r') as f:
                grants = json.load(f)
        
        print(f"\n📊 Scoring {len(grants)} grants...")
        
        # Score each grant
        scored_grants = []
        for grant in grants:
            score_result = self.score_grant(grant)
            grant_with_score = grant.copy()
            grant_with_score['match_score'] = score_result['total']
            grant_with_score['score_breakdown'] = score_result['breakdown']
            scored_grants.append(grant_with_score)
        
        # Sort by score
        scored_grants.sort(key=lambda x: x['match_score'], reverse=True)
        
        # Get top N
        top_grants = scored_grants[:top_n]
        
        # Save results
        output_dir = Path(__file__).parent.parent.parent / "data" / "drafts"
        output_dir.mkdir(parents=True, exist_ok=True)
        
        output_file = output_dir / f"top_grants_{datetime.now().strftime('%Y%m%d')}.json"
        with open(output_file, 'w') as f:
            json.dump({
                "date": datetime.now().isoformat(),
                "profile_summary": {
                    "name": self.profile.get('full_name'),
                    "applicant_type": self.profile.get('applicant_type'),
                    "areas": self.profile.get('areas_of_interest')
                },
                "top_grants": top_grants
            }, f, indent=2)
        
        # Display results
        print("\n" + "="*60)
        print("🏆 TOP 3 GRANT MATCHES")
        print("="*60)
        
        for i, grant in enumerate(top_grants, 1):
            print(f"\n{i}. {grant['title']}")
            print(f"   Score: {grant['match_score']:.1f}/100")
            print(f"   Source: {grant['source']}")
            print(f"   Deadline: {grant.get('deadline', 'Unknown')}")
            print(f"   Amount: {grant.get('funding_amount', 'Unknown')}")
            print(f"   URL: {grant.get('url', 'N/A')}")
        
        # Select best grant (top 1)
        best_grant = top_grants[0] if top_grants else None
        
        if best_grant:
            print("\n" + "="*60)
            print("🎯 SELECTED BEST MATCH FOR PROPOSAL:")
            print(f"   {best_grant['title']}")
            print(f"   Score: {best_grant['match_score']:.1f}/100")
            print("="*60)
            
            # Save selected grant
            selected_file = output_dir / "selected_grant.json"
            with open(selected_file, 'w') as f:
                json.dump({
                    "selected_grant": best_grant,
                    "selection_date": datetime.now().isoformat(),
                    "all_top_grants": top_grants
                }, f, indent=2)
            
            return best_grant
        
        return None

if __name__ == "__main__":
    matcher = GrantMatcher()
    best_grant = matcher.find_top_grants()
    
    if best_grant:
        print(f"\n✅ Best grant saved for proposal generation")
    else:
        print(f"\n⚠️ No suitable grants found today")
