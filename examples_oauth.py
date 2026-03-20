#!/usr/bin/env python3
"""
Example: Using LinkedInAuth to obtain credentials
Demonstrates the OAuth 2.0 authentication flow with LinkedIn
"""
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from linkedin_api import LinkedInAuth


def example_1_get_authorization_url():
    """Example 1: Generate authorization URL for user"""
    print("\n" + "="*70)
    print("Example 1: Generate Authorization URL")
    print("="*70 + "\n")
    
    client_id = "your_client_id_here"
    client_secret = "your_client_secret_here"
    
    auth = LinkedInAuth(client_id, client_secret)
    auth_url = auth.get_authorization_url()
    
    print(f"Authorization URL:\n{auth_url}\n")
    print("User should open this URL in browser and authorize the app.")


def example_2_get_credentials_from_code():
    """Example 2: Exchange authorization code for credentials"""
    print("\n" + "="*70)
    print("Example 2: Exchange Authorization Code for Credentials")
    print("="*70 + "\n")
    
    client_id = "your_client_id_here"
    client_secret = "your_client_secret_here"
    authorization_code = "authorization_code_from_callback"
    
    auth = LinkedInAuth(client_id, client_secret)
    
    # Get both access token and person URN in one call
    credentials = auth.get_credentials(authorization_code)
    
    if credentials:
        access_token, person_urn = credentials
        print(f"✓ Successfully obtained credentials!")
        print(f"  Access Token: {access_token[:30]}...")
        print(f"  Person URN: {person_urn}")
    else:
        print("✗ Failed to get credentials")


def example_3_step_by_step():
    """Example 3: Step-by-step credential retrieval"""
    print("\n" + "="*70)
    print("Example 3: Step-by-Step Credential Retrieval")
    print("="*70 + "\n")
    
    client_id = "your_client_id_here"
    client_secret = "your_client_secret_here"
    authorization_code = "authorization_code_from_callback"
    
    auth = LinkedInAuth(client_id, client_secret)
    
    # Step 1: Get access token
    print("Step 1: Exchanging authorization code for access token...")
    token_response = auth.get_access_token(authorization_code)
    
    if token_response:
        access_token = token_response['access_token']
        expires_in = token_response.get('expires_in', 'Unknown')
        print(f"✓ Got access token (expires in {expires_in} seconds)")
    else:
        print("✗ Failed to get access token")
        return
    
    # Step 2: Fetch person URN
    print("\nStep 2: Fetching person URN...")
    person_urn = auth.get_person_urn(access_token)
    
    if person_urn:
        print(f"✓ Got person URN: {person_urn}")
    else:
        print("✗ Failed to get person URN")
        return
    
    print("\n✓ Credentials retrieved successfully!")


def example_4_refresh_token():
    """Example 4: Refresh expired access token"""
    print("\n" + "="*70)
    print("Example 4: Refresh Expired Access Token")
    print("="*70 + "\n")
    
    client_id = "your_client_id_here"
    client_secret = "your_client_secret_here"
    refresh_token = "your_refresh_token_here"
    
    auth = LinkedInAuth(client_id, client_secret)
    
    print("Refreshing expired access token...")
    new_token_response = auth.refresh_access_token(refresh_token)
    
    if new_token_response:
        new_access_token = new_token_response['access_token']
        print(f"✓ Got new access token: {new_access_token[:30]}...")
    else:
        print("✗ Failed to refresh access token")


def example_5_with_linked_in_api():
    """Example 5: Use credentials with LinkedInAPI"""
    print("\n" + "="*70)
    print("Example 5: Using Credentials with LinkedInAPI")
    print("="*70 + "\n")
    
    from linkedin_api import LinkedInAPI
    
    access_token = "your_access_token"
    person_urn = "urn:li:person:123456789"
    
    # Create API client with credentials from auth
    linkedin_api = LinkedInAPI(access_token, person_urn)
    
    print(f"Created LinkedIn API client")
    print(f"Access Token: {access_token[:30]}...")
    print(f"Person URN: {person_urn}")
    print("\nNow you can post content using the API client!")
    
    # Example: Create a text post
    # post_id = linkedin_api.create_text_post("Hello LinkedIn!")
    # print(f"Posted with ID: {post_id}")


def main():
    """Run examples"""
    print("\n" + "="*70)
    print("LinkedIn OAuth 2.0 Authentication - Code Examples")
    print("="*70)
    
    print("""
This script demonstrates different ways to use the LinkedInAuth class
to obtain LinkedIn API credentials.

NOTE: These examples show the structure. To actually run them, you need
to replace placeholder values with real credentials.

For automated setup, use:
  python setup_credentials.py <client_id> <client_secret>

Available examples:
  1. Generate authorization URL
  2. Exchange code for credentials
  3. Step-by-step credential retrieval
  4. Refresh expired token
  5. Use credentials with LinkedIn API

""")
    
    # Show code examples
    print("\n" + "="*70)
    print("CODE EXAMPLES")
    print("="*70)
    
    example_1_get_authorization_url()
    example_2_get_credentials_from_code()
    example_3_step_by_step()
    example_4_refresh_token()
    example_5_with_linked_in_api()
    
    print("\n" + "="*70)
    print("For complete automation, use: python setup_credentials.py")
    print("="*70 + "\n")


if __name__ == '__main__':
    main()
