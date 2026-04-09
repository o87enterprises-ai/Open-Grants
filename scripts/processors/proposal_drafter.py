#!/usr/bin/env python3
"""
AI-Powered Grant Proposal Drafter
Uses OpenAI GPT (or local model) to draft tailored proposals
"""

import json
import sys
import os
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

# Load environment variables
load_dotenv()

class ProposalDrafter:
    def __init__(self):
        self.profile = self.load_profile()
        self.selected_grant = self.load_selected_grant()
        
        # Initialize OpenAI (if API key present)
        self.openai_key = os.getenv('OPENAI_API_KEY')
        if self.openai_key:
            try:
                import openai
                openai.api_key = self.openai_key
                self.use_openai = True
                self.openai = openai
            except ImportError:
                self.use_openai = False
                print("⚠️ OpenAI package not installed. Using template-based drafting.")
        else:
            self.use_openai = False
            print("⚠️ No OpenAI API key found. Using template-based drafting.")
    
    def load_profile(self):
        """Load user profile"""
        profile_path = Path(__file__).parent.parent.parent / "data" / "profiles" / "user_profile.json"
        with open(profile_path, 'r') as f:
            return json.load(f)
    
    def load_selected_grant(self):
        """Load the selected grant from matching step"""
        selected_path = Path(__file__).parent.parent.parent / "data" / "drafts" / "selected_grant.json"
        
        if not selected_path.exists():
            print("❌ No selected grant found. Run grant matcher first.")
            sys.exit(1)
        
        with open(selected_path, 'r') as f:
            return json.load(f)['selected_grant']
    
    def draft_with_ai(self):
        """Use AI to draft a tailored proposal"""
        if not self.use_openai:
            return self.draft_with_template()
        
        print("🤖 Generating AI-powered proposal...")
        
        prompt = f"""
        You are a professional grant writer. Draft a compelling grant proposal for the following:
        
        GRANT OPPORTUNITY:
        Title: {self.selected_grant['title']}
        Agency: {self.selected_grant.get('agency', 'Unknown')}
        Description: {self.selected_grant.get('description', '')}
        Eligibility: {self.selected_grant.get('eligibility', '')}
        
        APPLICANT PROFILE:
        Name: {self.profile.get('full_name')}
        Type: {self.profile.get('applicant_type')}
        Organization: {self.profile.get('organization', 'N/A')}
        Mission: {self.profile.get('mission_statement', 'N/A')}
        
        PROJECT DESCRIPTION:
        {self.profile.get('project_description', '')}
        
        Areas of Interest: {', '.join(self.profile.get('areas_of_interest', []))}
        Keywords: {', '.join(self.profile.get('keywords', []))}
        
        Please draft a complete grant proposal with the following sections:
        1. Executive Summary (2-3 paragraphs)
        2. Statement of Need (1-2 paragraphs)
        3. Project Description (2-3 paragraphs)
        4. Goals and Objectives (bullet points)
        5. Evaluation Plan (1 paragraph)
        6. Budget Summary (outline)
        7. Organizational Capacity (1 paragraph)
        
        Make it compelling, professional, and tailored to this specific grant opportunity.
        """
        
        try:
            from openai import OpenAI
            client = OpenAI(api_key=self.openai_key)
            
            response = client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are an expert grant writer with 20 years of experience."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=2000
            )
            
            proposal_text = response.choices[0].message.content
            return proposal_text
            
        except ImportError:
            # Old openai package
            try:
                import openai
                response = openai.ChatCompletion.create(
                    model="gpt-4",
                    messages=[
                        {"role": "system", "content": "You are an expert grant writer with 20 years of experience."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.7,
                    max_tokens=2000
                )
                
                proposal_text = response.choices[0].message.content
                return proposal_text
            except Exception as e:
                print(f"❌ AI drafting failed: {e}")
                return self.draft_with_template()
        except Exception as e:
            print(f"❌ AI drafting failed: {e}")
            return self.draft_with_template()
    
    def draft_with_template(self):
        """Fallback: Use template-based proposal"""
        print("📝 Using template-based proposal generation...")
        
        template = f"""
GRANT PROPOSAL: {self.selected_grant['title']}
Date: {datetime.now().strftime('%B %d, %Y')}
Submitted by: {self.profile.get('full_name')}
Organization: {self.profile.get('organization', 'N/A')}
Email: {self.profile.get('email')}

================================================================================
EXECUTIVE SUMMARY
================================================================================

{self.profile.get('project_description', 'Our organization seeks funding to support our mission.')}

This proposal requests funding from {self.selected_grant.get('agency', 'the grantor')} to support these critical initiatives. The requested amount of {self.selected_grant.get('funding_amount', 'to be determined')} will enable us to achieve significant impact in our target community.

================================================================================
STATEMENT OF NEED
================================================================================

{self.profile.get('full_name', 'Our organization')} has identified a critical need in our community related to {', '.join(self.profile.get('areas_of_interest', ['our field']))}. 

The problem we address affects numerous individuals and requires immediate attention. Without intervention, the situation will continue to deteriorate, affecting vulnerable populations and creating long-term negative consequences.

With the requested funding, we will address this need through innovative approaches and proven methods, leveraging our expertise and community partnerships to create lasting change.

================================================================================
PROJECT DESCRIPTION
================================================================================

Our project will leverage our expertise in {', '.join(self.profile.get('areas_of_interest', ['our field']))} to achieve meaningful outcomes. 

Key activities will include:

• Activity 1: Initial implementation and setup phase
  - Establish project infrastructure
  - Recruit and train staff/volunteers
  - Develop materials and resources

• Activity 2: Community engagement and outreach
  - Partner with local organizations
  - Conduct workshops and events
  - Gather feedback from stakeholders

• Activity 3: Program delivery and evaluation
  - Implement core program activities
  - Monitor progress and outcomes
  - Adjust approach based on data

• Activity 4: Documentation and dissemination
  - Record lessons learned
  - Share best practices
  - Prepare final reports

================================================================================
GOALS AND OBJECTIVES
================================================================================

Goal 1: Achieve measurable impact in our target area
  • Objective 1.1: Complete initial phase within 3 months
  • Objective 1.2: Engage 100+ participants/beneficiaries
  • Objective 1.3: Document outcomes for reporting

Goal 2: Build sustainable capacity
  • Objective 2.1: Train 10+ staff/volunteers
  • Objective 2.2: Establish 5+ community partnerships
  • Objective 2.3: Develop replicable model

Goal 3: Create lasting change
  • Objective 3.1: Achieve 80% participant satisfaction
  • Objective 3.2: Demonstrate measurable improvement in key metrics
  • Objective 3.3: Secure follow-up funding for continuation

================================================================================
EVALUATION PLAN
================================================================================

Success will be measured through quantitative metrics and qualitative feedback. 

Quantitative Measures:
• Number of participants served
• Pre/post assessment scores
• Retention and completion rates
• Cost per beneficiary

Qualitative Measures:
• Participant testimonials
• Stakeholder interviews
• Case studies

Regular reporting will ensure accountability and continuous improvement. We will submit quarterly progress reports and a final comprehensive report at project completion.

================================================================================
BUDGET SUMMARY
================================================================================

Personnel:
  Project Director (50% time):           $XX,XXX
  Program Coordinator (100% time):       $XX,XXX
  Support Staff (50% time):              $XX,XXX
  Subtotal Personnel:                    $XX,XXX

Operations:
  Rent/Utilities:                        $XX,XXX
  Equipment/Technology:                  $XX,XXX
  Supplies/Materials:                    $XX,XXX
  Travel:                                $XX,XXX
  Subtotal Operations:                   $XX,XXX

Program Direct Costs:
  Participant Support:                   $XX,XXX
  Outreach/Marketing:                    $XX,XXX
  Evaluation:                            $XX,XXX
  Subtotal Program:                      $XX,XXX

Indirect Costs (10%):                    $XX,XXX

================================================================================
TOTAL REQUEST: {self.selected_grant.get('funding_amount', '$XX,XXX')}
================================================================================

================================================================================
ORGANIZATIONAL CAPACITY
================================================================================

{self.profile.get('full_name', 'Our organization')} brings extensive experience and proven capability to execute this project successfully.

Key Qualifications:
• {self.profile.get('previous_grants_awarded', 'Multiple')} previous grants awarded
• Total funding received: ${self.profile.get('total_funding_received', '0')}
• Years of experience in the field
• Strong community partnerships
• Proven track record of successful project implementation

Our team has the expertise, infrastructure, and commitment necessary to deliver exceptional results and maximize the impact of this investment.

================================================================================
CONCLUSION
================================================================================

We respectfully request {self.selected_grant.get('agency', 'your organization')}'s support for this critical initiative. With your partnership, we will create meaningful, lasting change in our community.

Thank you for your consideration.

Respectfully submitted,

{self.profile.get('full_name')}
{self.profile.get('email')}
{self.profile.get('phone')}
"""
        
        return template
    
    def save_proposal(self):
        """Save the drafted proposal for review"""
        proposal_text = self.draft_with_ai()
        
        # Create proposal document
        proposal = {
            "grant": self.selected_grant,
            "applicant": self.profile,
            "proposal_text": proposal_text,
            "draft_date": datetime.now().isoformat(),
            "status": "draft"
        }
        
        # Save to file
        output_dir = Path(__file__).parent.parent.parent / "data" / "drafts"
        output_dir.mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # Save as JSON
        json_file = output_dir / f"proposal_{timestamp}.json"
        with open(json_file, 'w') as f:
            json.dump(proposal, f, indent=2)
        
        # Save as text file for easy review
        txt_file = output_dir / f"proposal_{timestamp}.txt"
        with open(txt_file, 'w') as f:
            f.write(proposal_text)
        
        print(f"\n✅ Proposal drafted and saved:")
        print(f"   JSON: {json_file}")
        print(f"   Text: {txt_file}")
        
        return json_file, txt_file
    
    def wait_for_approval(self, proposal_file):
        """Wait for user approval of the proposal"""
        print("\n" + "="*60)
        print("📝 PROPOSAL READY FOR REVIEW")
        print("="*60)
        print(f"\nProposal saved to: {proposal_file}")
        print("\nPlease review the proposal and approve for submission.")
        print("\nOptions:")
        print("  1. Approve and submit")
        print("  2. Reject and discard")
        print("  3. Edit manually (then approve)")
        
        while True:
            choice = input("\nYour choice (1/2/3): ").strip()
            
            if choice == "1":
                print("\n✅ Proposal approved! Ready for submission.")
                return True
            elif choice == "2":
                print("\n❌ Proposal rejected. Aborting submission.")
                return False
            elif choice == "3":
                print(f"\n📝 Please edit the proposal file: {proposal_file}")
                input("Press ENTER when you've finished editing and saved the file...")
                return self.wait_for_approval(proposal_file)  # Re-check after editing
            else:
                print("Invalid choice. Please enter 1, 2, or 3.")

if __name__ == "__main__":
    drafter = ProposalDrafter()
    json_file, txt_file = drafter.save_proposal()
    
    # Wait for approval
    if drafter.wait_for_approval(txt_file):
        # Create approval flag
        approval_file = Path(__file__).parent.parent.parent / "data" / "drafts" / "approved_proposal.json"
        with open(approval_file, 'w') as f:
            json.dump({
                "approved": True,
                "proposal_file": str(json_file),
                "approved_date": datetime.now().isoformat()
            }, f, indent=2)
        print("\n✅ Approval recorded. Run submission script to finalize.")
    else:
        print("\n❌ Process cancelled.")
