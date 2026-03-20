#!/usr/bin/env python3
"""
LinkedIn Credentials Setup Script
Simple CLI to obtain LinkedIn API credentials
"""
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

import urllib3
from urllib3.exceptions import InsecureRequestWarning

# Suppress the InsecureRequestWarning
urllib3.disable_warnings(category=InsecureRequestWarning)

import logging
from linkedin_auth_setup import LinkedInAuthSetup

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    """Main entry point"""
    print("\n" + "="*70)
    print("LinkedIn OAuth 2.0 Credentials Setup")
    print("="*70)
    
    # Check if credentials provided as arguments
    if len(sys.argv) >= 3:
        client_id = sys.argv[1]
        client_secret = sys.argv[2]
    else:
        print("\nYou'll need your LinkedIn App credentials.")
        print("Get them from: https://www.linkedin.com/developers/apps\n")
        
        client_id = input("Enter your Client ID: ").strip()
        if not client_id:
            print("❌ Client ID is required")
            sys.exit(1)
        
        client_secret = input("Enter your Client Secret: ").strip()
        if not client_secret:
            print("❌ Client Secret is required")
            sys.exit(1)
    
    # Create setup helper
    setup = LinkedInAuthSetup(client_id, client_secret)
    
    # Display instructions
    print("\n" + setup.get_auth_instructions())
    
    input("\nPress Enter to continue with OAuth authorization...")
    
    # Run interactive OAuth setup
    credentials = setup.interactive_setup()
    
    if credentials:
        access_token, person_urn = credentials
        
        # Ask if user wants to save to .env
        print("\n" + "="*70)
        save_choice = input("Save credentials to .env file? [y/N]: ").strip().lower()
        
        if save_choice == 'y':
            setup.save_credentials(access_token, person_urn)
            print("\n" + "="*70)
            print("✅ Setup Complete!")
            print("="*70)
            print("\nYou can now run the LinkedIn Content Automation:")
            print("  python main.py --mode interactive")
            print()
        else:
            print("\n" + "="*70)
            print("📝 Manual Configuration Required")
            print("="*70)
            print("\nAdd these to your .env file:\n")
            print(f"LINKEDIN_ACCESS_TOKEN={access_token}")
            print(f"LINKEDIN_PERSON_URN={person_urn}")
            print()
    else:
        print("\n❌ Authentication failed. Please try again.")
        sys.exit(1)


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ Setup cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        logger.exception("Setup error")
        sys.exit(1)
