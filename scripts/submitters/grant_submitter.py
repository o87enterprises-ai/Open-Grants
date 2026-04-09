#!/usr/bin/env python3
"""
Grant Submitter - Delivers final approved proposal
"""

import json
import sys
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
from pathlib import Path
from datetime import datetime
import argparse

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

class GrantSubmitter:
    def __init__(self):
        self.profile = self.load_profile()
        self.approved_proposal = self.load_approved_proposal()
        self.proposal_data = self.load_proposal_data()
    
    def load_profile(self):
        """Load user profile"""
        profile_path = Path(__file__).parent.parent.parent / "data" / "profiles" / "user_profile.json"
        with open(profile_path, 'r') as f:
            return json.load(f)
    
    def load_approved_proposal(self):
        """Load the approved proposal flag"""
        approval_path = Path(__file__).parent.parent.parent / "data" / "drafts" / "approved_proposal.json"
        
        if not approval_path.exists():
            print("❌ No approved proposal found. Run proposal drafter and approve first.")
            sys.exit(1)
        
        with open(approval_path, 'r') as f:
            return json.load(f)
    
    def load_proposal_data(self):
        """Load the full proposal data"""
        proposal_file = self.approved_proposal.get('proposal_file')
        
        if not proposal_file or not Path(proposal_file).exists():
            print(f"❌ Proposal file not found: {proposal_file}")
            sys.exit(1)
        
        with open(proposal_file, 'r') as f:
            return json.load(f)
    
    def generate_submission_package(self):
        """Generate final submission files"""
        print("\n📦 Generating submission package...")
        
        grant = self.proposal_data['grant']
        proposal_text = self.proposal_data['proposal_text']
        
        # Create submission directory
        submission_dir = Path(__file__).parent.parent.parent / "data" / "submissions"
        submission_dir.mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # Save final proposal
        final_proposal_file = submission_dir / f"final_proposal_{timestamp}.txt"
        with open(final_proposal_file, 'w') as f:
            f.write(proposal_text)
        
        # Create submission metadata
        submission_metadata = {
            "submission_id": f"GRANT_{timestamp}",
            "submission_date": datetime.now().isoformat(),
            "grant": {
                "title": grant['title'],
                "agency": grant.get('agency'),
                "deadline": grant.get('deadline'),
                "url": grant.get('url')
            },
            "applicant": {
                "name": self.profile['full_name'],
                "email": self.profile['email'],
                "organization": self.profile.get('organization')
            },
            "files": [
                str(final_proposal_file)
            ],
            "status": "ready_for_submission"
        }
        
        metadata_file = submission_dir / f"submission_metadata_{timestamp}.json"
        with open(metadata_file, 'w') as f:
            json.dump(submission_metadata, f, indent=2)
        
        print(f"✅ Submission package generated:")
        print(f"   Proposal: {final_proposal_file}")
        print(f"   Metadata: {metadata_file}")
        
        return submission_metadata
    
    def deliver_via_email(self, submission_metadata):
        """Email the submission to required parties"""
        print("\n📧 Delivering submission via email...")
        
        # Get recipient email (grantor's email from config or prompt)
        recipient_email = input("Enter grantor's email address for submission: ").strip()
        
        # Configure SMTP (using environment variables or prompt)
        smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
        smtp_port = int(os.getenv('SMTP_PORT', 587))
        sender_email = os.getenv('SENDER_EMAIL')
        sender_password = os.getenv('SENDER_PASSWORD')
        
        if not sender_email:
            sender_email = input("Enter your email address for sending: ").strip()
            sender_password = input("Enter your email password (will not be saved): ").strip()
        
        # Create email
        msg = MIMEMultipart()
        msg['From'] = sender_email
        msg['To'] = recipient_email
        msg['Cc'] = self.profile['email']  # Copy to applicant
        msg['Subject'] = f"Grant Application: {submission_metadata['grant']['title']}"
        
        body = f"""
Dear Grant Review Committee,

Please find attached the grant application for:

{submission_metadata['grant']['title']}

Submitted by: {self.profile['full_name']}
Organization: {self.profile.get('organization', 'Individual')}
Submission ID: {submission_metadata['submission_id']}

Thank you for your consideration.

Sincerely,
{self.profile['full_name']}
"""
        
        msg.attach(MIMEText(body, 'plain'))
        
        # Attach proposal
        proposal_file = Path(submission_metadata['files'][0])
        with open(proposal_file, 'rb') as f:
            attachment = MIMEApplication(f.read(), _subtype="txt")
            attachment.add_header('Content-Disposition', 'attachment', filename=proposal_file.name)
            msg.attach(attachment)
        
        # Send email
        try:
            server = smtplib.SMTP(smtp_server, smtp_port)
            server.starttls()
            server.login(sender_email, sender_password)
            server.send_message(msg)
            server.quit()
            
            print(f"✅ Email sent to: {recipient_email}")
            print(f"✅ Copy sent to: {self.profile['email']}")
            
            # Record submission
            submission_metadata['email_sent'] = {
                "to": recipient_email,
                "cc": self.profile['email'],
                "sent_at": datetime.now().isoformat()
            }
            
            return True
            
        except Exception as e:
            print(f"❌ Failed to send email: {e}")
            return False
    
    def deliver_via_api(self, submission_metadata):
        """Alternative: Submit via API if grant supports it"""
        print("\n🔌 Attempting API submission (if supported)...")
        
        grant_url = submission_metadata['grant'].get('url')
        
        if grant_url and 'grants.gov' in grant_url:
            print(f"   Grant requires submission via Grants.gov website")
            print(f"   Please visit: {grant_url}")
            print(f"   Use submission ID: {submission_metadata['submission_id']}")
        
        return False
    
    def deliver_manually(self, submission_metadata):
        """Provide manual submission instructions"""
        print("\n📋 MANUAL SUBMISSION INSTRUCTIONS:")
        print("="*60)
        print(f"\n1. Go to: {submission_metadata['grant'].get('url', 'grant website')}")
        print(f"\n2. Use Submission ID: {submission_metadata['submission_id']}")
        print(f"\n3. Upload proposal file: {submission_metadata['files'][0]}")
        print(f"\n4. Applicant info: {self.profile['full_name']} | {self.profile['email']}")
        print("\n" + "="*60)
        
        input("\nPress ENTER after you've submitted manually...")
        
        # Record manual submission
        submission_metadata['manual_submission'] = {
            "completed": True,
            "completed_at": datetime.now().isoformat()
        }
        
        return True
    
    def submit(self):
        """Main submission workflow"""
        print("\n" + "="*60)
        print("📤 GRANT SUBMISSION SYSTEM")
        print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*60)
        
        # Generate submission package
        metadata = self.generate_submission_package()
        
        print("\n" + "="*60)
        print("SELECT DELIVERY METHOD:")
        print("1. Email submission")
        print("2. API/Web submission (will provide instructions)")
        print("3. Manual submission (instructions only)")
        print("="*60)
        
        choice = input("\nYour choice (1/2/3): ").strip()
        
        success = False
        if choice == "1":
            success = self.deliver_via_email(metadata)
        elif choice == "2":
            success = self.deliver_via_api(metadata)
        elif choice == "3":
            success = self.deliver_manually(metadata)
        else:
            print("Invalid choice. Aborting.")
            return False
        
        if success:
            # Save final submission record
            final_record = Path(__file__).parent.parent.parent / "data" / "submissions" / f"final_submission_{datetime.now().strftime('%Y%m%d')}.json"
            with open(final_record, 'w') as f:
                json.dump(metadata, f, indent=2)
            
            print("\n" + "="*60)
            print("🎉 SUBMISSION COMPLETE!")
            print(f"   Record saved to: {final_record}")
            print("="*60)
            
            return True
        else:
            print("\n❌ Submission failed. Please check logs and try again.")
            return False

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Submit approved grant proposal')
    parser.add_argument('--auto', action='store_true', help='Auto-submit without prompts')
    
    args = parser.parse_args()
    
    submitter = GrantSubmitter()
    submitter.submit()
