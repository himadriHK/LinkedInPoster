"""LinkedIn OAuth 2.0 Setup and Credential Management"""
import logging
from typing import Optional, Tuple
from linkedin_api import LinkedInAuth

logger = logging.getLogger(__name__)


class LinkedInAuthSetup:
    """Helper class for easy LinkedIn OAuth setup"""
    
    def __init__(self, client_id: str, client_secret: str):
        """
        Initialize the auth setup helper
        
        Args:
            client_id: LinkedIn app client ID
            client_secret: LinkedIn app client secret
        """
        self.auth = LinkedInAuth(client_id, client_secret)
    
    def interactive_setup(self) -> Optional[Tuple[str, str]]:
        """
        Interactive setup wizard to obtain credentials
        
        Returns:
            Tuple of (access_token, person_urn) or None if failed
        """
        print("\n" + "="*60)
        print("LinkedIn OAuth 2.0 Authentication Setup")
        print("="*60 + "\n")
        
        # Step 1: Generate authorization URL
        print("Step 1: Authorization")
        print("-" * 40)
        auth_url = self.auth.get_authorization_url()
        
        print("To continue, you need to authorize this application:")
        print(f"\n🔗 Open this URL in your browser:\n{auth_url}\n")
        print("After clicking 'Allow', you'll be redirected to a callback URL.")
        print("The URL will contain an authorization code parameter: ?code=...\n")
        
        # Step 2: Get authorization code from user
        auth_code = input("Paste the authorization code here: ").strip()
        if not auth_code:
            logger.error("Authorization code is required")
            return None
        
        # Step 3: Exchange code for access token and get person URN
        print("\nStep 2: Retrieving credentials...")
        print("-" * 40)
        
        credentials = self.auth.get_credentials(auth_code)
        
        if not credentials:
            print("\n❌ Failed to retrieve credentials")
            return None
        
        access_token, person_urn = credentials
        
        print(f"\n✅ Successfully obtained credentials!")
        print(f"Access Token: {access_token[:20]}...{access_token[-10:]}")
        print(f"Person URN: {person_urn}\n")
        
        return credentials
    
    def save_credentials(
        self,
        access_token: str,
        person_urn: str,
        env_file: str = '.env'
    ) -> bool:
        """
        Save credentials to .env file
        
        Args:
            access_token: LinkedIn access token
            person_urn: LinkedIn person URN
            env_file: Path to .env file
            
        Returns:
            True if successful
        """
        try:
            # Read existing .env content
            try:
                with open(env_file, 'r') as f:
                    content = f.read()
            except FileNotFoundError:
                content = ""
            
            # Update or add LinkedIn credentials
            lines = content.split('\n')
            updated_lines = []
            
            token_found = False
            urn_found = False
            
            for line in lines:
                if line.startswith('LINKEDIN_ACCESS_TOKEN='):
                    updated_lines.append(f'LINKEDIN_ACCESS_TOKEN={access_token}')
                    token_found = True
                elif line.startswith('LINKEDIN_PERSON_URN='):
                    updated_lines.append(f'LINKEDIN_PERSON_URN={person_urn}')
                    urn_found = True
                else:
                    updated_lines.append(line)
            
            # Add missing lines
            if not token_found:
                updated_lines.append(f'LINKEDIN_ACCESS_TOKEN={access_token}')
            if not urn_found:
                updated_lines.append(f'LINKEDIN_PERSON_URN={person_urn}')
            
            # Write back to .env
            with open(env_file, 'w') as f:
                f.write('\n'.join(updated_lines))
            
            logger.info(f"Credentials saved to {env_file}")
            print(f"✅ Credentials saved to {env_file}")
            return True
        
        except Exception as e:
            logger.error(f"Error saving credentials: {str(e)}")
            print(f"❌ Error saving credentials: {str(e)}")
            return False
    
    def get_auth_instructions(self) -> str:
        """
        Get setup instructions for LinkedIn credentials
        
        Returns:
            Formatted instructions string
        """
        instructions = """
LinkedIn API Credential Setup Instructions
==========================================

1. Go to LinkedIn Developer Portal:
   https://www.linkedin.com/developers/apps

2. Create a new application (or select existing):
   - App name: "LinkedIn Content Poster"
   - Application URL: https://yourdomain.com
   - Legal agreement: Accept

3. In Settings tab, copy:
   - Client ID
   - Client secret

4. In the Auth tab, set Authorized redirect URL:
   - http://localhost:8000/callback

5. Add the "Share on LinkedIn" product:
   - Go to Products tab
   - Add "Share on LinkedIn"
   - This grants the w_member_social scope

6. Run this setup with your Client ID and Secret:
   python linkedin_setup.py <client_id> <client_secret>

7. Follow the interactive prompts to authorize and get credentials.
"""
        return instructions.strip()


def main():
    """Main setup function"""
    import sys
    import os
    
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    if len(sys.argv) < 3:
        print("Usage: python linkedin_auth_setup.py <client_id> <client_secret>")
        print("\nOr get instructions:")
        setup = LinkedInAuthSetup("dummy_id", "dummy_secret")
        print(setup.get_auth_instructions())
        sys.exit(1)
    
    client_id = sys.argv[1]
    client_secret = sys.argv[2]
    
    # Create setup helper
    setup = LinkedInAuthSetup(client_id, client_secret)
    
    # Run interactive setup
    credentials = setup.interactive_setup()
    
    if credentials:
        access_token, person_urn = credentials
        
        # Ask if user wants to save to .env
        save_choice = input("\nSave credentials to .env file? [y/N]: ").strip().lower()
        if save_choice == 'y':
            setup.save_credentials(access_token, person_urn)
            print("\n✅ Setup complete! You can now run the main application.")
        else:
            print(f"\n📝 Save these manually to .env:")
            print(f"LINKEDIN_ACCESS_TOKEN={access_token}")
            print(f"LINKEDIN_PERSON_URN={person_urn}")
    else:
        print("\n❌ Setup failed")
        sys.exit(1)


if __name__ == '__main__':
    main()
