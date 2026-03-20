"""LinkedIn API integration for posting content"""
import certifi
import requests
import logging
import json
from typing import Optional, Dict, Any, Tuple
from pathlib import Path
import time
from urllib.parse import urlencode

logger = logging.getLogger(__name__)


class LinkedInAuth:
    """Handle LinkedIn OAuth 2.0 authentication and credential retrieval"""
    
    AUTH_URL = "https://www.linkedin.com/oauth/v2/authorization"
    TOKEN_URL = "https://www.linkedin.com/oauth/v2/accessToken"
    API_BASE_URL = "https://api.linkedin.com/v2"
    
    def __init__(self, client_id: str, client_secret: str, redirect_uri: str = "http://localhost:8000/callback"):
        """
        Initialize LinkedIn OAuth client
        
        Args:
            client_id: LinkedIn application client ID
            client_secret: LinkedIn application client secret
            redirect_uri: Redirect URI registered with LinkedIn app
        """
        self.client_id = client_id
        self.client_secret = client_secret
        self.redirect_uri = redirect_uri
    
    def get_authorization_url(self, state: Optional[str] = None) -> str:
        """
        Generate the authorization URL for user login
        
        Args:
            state: Optional state parameter for security
            
        Returns:
            Authorization URL to redirect user to
        """
        params = {
            'response_type': 'code',
            'client_id': self.client_id,
            'redirect_uri': self.redirect_uri,
            'scope': 'w_member_social openid profile email'
        }
        
        if state:
            params['state'] = state
        
        auth_url = f"{self.AUTH_URL}?{urlencode(params)}"
        logger.info(f"Generated authorization URL: {auth_url}")
        return auth_url
    
    def fetch_authorization_code(self,authroization_url:str) -> Optional[str]:
        req=requests.get(authroization_url,timeout=30,verify=False)
        if req.status_code==200:
            logger.info("Successfully fetched authorization code")
            return req.text
        else:
            logger.error(f"Failed to fetch authorization code: {req.status_code}")
            return None

    
    def get_authorization_code_from_url(self, callback_url: str) -> Optional[str]:
        """
        Extract authorization code from LinkedIn callback URL
        
        Args:
            callback_url: Full URL received in the redirect after user login
        Returns:
            Authorization code or None if not found
        """
        try:
            from urllib.parse import urlparse, parse_qs
            
            parsed_url = urlparse(callback_url)
            query_params = parse_qs(parsed_url.query)
            code = query_params.get('code', [None])[0]
            
            if code:
                logger.info("Successfully extracted authorization code")
                return code
            else:
                logger.error("Authorization code not found in callback URL")
                return None
        
        except Exception as e:
            logger.error(f"Error extracting authorization code: {str(e)}")
            return None
    
    
    def get_access_token(self, authorization_code: str) -> Optional[Dict[str, Any]]:
        """
        Exchange authorization code for access token
        
        Args:
            authorization_code: Authorization code from LinkedIn callback
            
        Returns:
            Token response containing access_token, expires_in, etc.
        """
        try:
            payload = {
                'grant_type': 'authorization_code',
                'code': authorization_code,
                'client_id': self.client_id,
                'client_secret': self.client_secret,
                'redirect_uri': self.redirect_uri
            }
            
            response = requests.post(
                self.TOKEN_URL,
                data=payload,
                timeout=30,
                verify=False
            )
            response.raise_for_status()
            
            token_data = response.json()
            logger.info(f"Successfully obtained access token (expires in {token_data.get('expires_in')} seconds)")
            return token_data.get('access_token')
        
        except requests.exceptions.RequestException as e:
            logger.error(f"Error obtaining access token: {str(e)}")
            return None
    
    def refresh_access_token(self, refresh_token: str) -> Optional[Dict[str, Any]]:
        """
        Refresh an expired access token
        
        Args:
            refresh_token: Refresh token from previous token response
            
        Returns:
            New token response or None if failed
        """
        try:
            payload = {
                'grant_type': 'refresh_token',
                'refresh_token': refresh_token,
                'client_id': self.client_id,
                'client_secret': self.client_secret
            }
            
            response = requests.post(
                self.TOKEN_URL,
                data=payload,
                timeout=30,
                verify=False
            )
            response.raise_for_status()
            
            token_data = response.json()
            logger.info("Successfully refreshed access token")
            return token_data
        
        except requests.exceptions.RequestException as e:
            logger.error(f"Error refreshing access token: {str(e)}")
            return None
    
    def get_person_urn(self, access_token: str) -> Optional[str]:
        """
        Fetch the authenticated user's Person URN
        
        Args:
            access_token: LinkedIn access token
            
        Returns:
            Person URN (e.g., urn:li:person:8675309) or None if failed
        """
        try:
            headers = {
                'Authorization': f'Bearer {access_token}',
                'Accept': '*/*',
                'User-Agent': 'LinkedInAPI/1.0'
            }
            
            response = requests.get(
                f"{self.API_BASE_URL}/userinfo",
                headers=headers,
                timeout=30,
                verify=False
            )
            response.raise_for_status()
            
            data = response.json()
            person_id = data.get('sub')
            
            if person_id:
                person_urn = f"urn:li:person:{person_id}"
                logger.info(f"Successfully retrieved Person URN: {person_urn}")
                return person_urn
            else:
                logger.error("Person ID not found in response")
                return None
        
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching person URN: {str(e)}")
            return None
    
    def get_credentials(self, authorization_code: str) -> Optional[Tuple[str, str]]:
        """
        Complete OAuth flow to get both access token and person URN
        
        Args:
            authorization_code: Authorization code from LinkedIn callback
            
        Returns:
            Tuple of (access_token, person_urn) or None if failed
        """
        try:
            # Step 1: Exchange code for access token
            token_response = self.get_access_token(authorization_code)
            if not token_response:
                logger.error("Failed to get access token")
                return None
            
            access_token = token_response.get('access_token')
            if not access_token:
                logger.error("Access token not found in response")
                return None
            
            # Step 2: Fetch person URN
            person_urn = self.get_person_urn(access_token)
            if not person_urn:
                logger.error("Failed to get person URN")
                return None
            
            logger.info("✓ Successfully obtained credentials")
            return (access_token, person_urn)
        
        except Exception as e:
            logger.error(f"Error in credential retrieval: {str(e)}")
            return None


class LinkedInAPI:
    """Handle LinkedIn API interactions"""
    
    BASE_URL = "https://api.linkedin.com/v2"
    MAX_RETRIES = 3
    RETRY_DELAY = 2  # seconds
    
    def __init__(self, access_token: str, person_urn: str):
        """
        Initialize LinkedIn API client
        
        Args:
            access_token: OAuth 2.0 access token
            person_urn: Person URN (e.g., urn:li:person:8675309)
        """
        self.access_token = access_token
        self.person_urn = person_urn
        self.headers = {
            'Authorization': f'Bearer {access_token}',
            'X-Restli-Protocol-Version': '2.0.0',
            'Content-Type': 'application/json'
        }
    
    def upload_image(self, image_path: str) -> Optional[str]:
        """
        Upload an image to LinkedIn
        
        Args:
            image_path: Path to the image file
            
        Returns:
            Asset URN of uploaded image or None if failed
        """
        try:
            # Step 1: Register the upload
            register_response = self._register_image_upload()
            if not register_response:
                logger.error("Failed to register image upload")
                return None
            
            upload_url = register_response.get('uploadMechanism', {}).get(
                'com.linkedin.digitalmedia.uploading.MediaUploadHttpRequest', {}
            ).get('uploadUrl')
            
            asset_urn = register_response.get('asset')
            
            if not upload_url or not asset_urn:
                logger.error("Missing uploadUrl or asset in registration response")
                return None
            
            logger.info(f"Registered upload with asset: {asset_urn}")
            
            # Step 2: Upload the image file
            if not self._upload_image_file(upload_url, image_path):
                logger.error("Failed to upload image file")
                return None
            
            logger.info(f"Successfully uploaded image: {asset_urn}")
            return asset_urn
        
        except Exception as e:
            logger.error(f"Error uploading image: {str(e)}")
            return None
    
    def _register_image_upload(self) -> Optional[Dict[str, Any]]:
        """
        Register an image upload with LinkedIn
        
        Returns:
            Registration response with upload URL and asset
        """
        url = f"{self.BASE_URL}/assets?action=registerUpload"
        
        payload = {
            "registerUploadRequest": {
                "recipes": [
                    "urn:li:digitalmediaRecipe:feedshare-image"
                ],
                "owner": self.person_urn,
                "serviceRelationships": [
                    {
                        "relationshipType": "OWNER",
                        "identifier": "urn:li:userGeneratedContent"
                    }
                ]
            }
        }
        
        try:
            response = requests.post(
                url,
                json=payload,
                headers=self.headers,
                timeout=30,
                verify=False
            )
            response.raise_for_status()
            
            data = response.json()
            return data.get('value', {})
        
        except requests.exceptions.RequestException as e:
            logger.error(f"Error registering image upload: {str(e)}")
            return None
    
    def _upload_image_file(self, upload_url: str, image_path: str) -> bool:
        """
        Upload image file to the provided URL
        
        Args:
            upload_url: URL for uploading
            image_path: Path to image file
            
        Returns:
            True if successful
        """
        try:
            with open(image_path, 'rb') as f:
                headers = {
                    'Authorization': f'Bearer {self.access_token}'
                }
                
                response = requests.put(
                    upload_url,
                    data=f.read(),
                    headers=headers,
                    timeout=60,
                    verify=False
                )
                response.raise_for_status()
            
            logger.info("Image file uploaded successfully")
            return True
        
        except Exception as e:
            logger.error(f"Error uploading image file: {str(e)}")
            return False
    
    def create_text_post(
        self,
        text: str,
        visibility: str = "PUBLIC"
    ) -> Optional[str]:
        """
        Create a text-only post on LinkedIn
        
        Args:
            text: Post content
            visibility: Visibility level (PUBLIC or CONNECTIONS)
            
        Returns:
            Post ID or None if failed
        """
        url = f"{self.BASE_URL}/ugcPosts"
        
        payload = {
            "author": self.person_urn,
            "lifecycleState": "PUBLISHED",
            "specificContent": {
                "com.linkedin.ugc.ShareContent": {
                    "shareCommentary": {
                        "text": text
                    },
                    "shareMediaCategory": "NONE"
                }
            },
            "visibility": {
                "com.linkedin.ugc.MemberNetworkVisibility": visibility
            }
        }
        
        return self._make_post_request(url, payload)
    
    def create_image_post(
        self,
        text: str,
        image_asset_urn: str,
        image_title: str = "",
        image_description: str = "",
        visibility: str = "PUBLIC"
    ) -> Optional[str]:
        """
        Create a post with an image on LinkedIn
        
        Args:
            text: Post content
            image_asset_urn: URN of uploaded image asset
            image_title: Title for the image
            image_description: Description for the image
            visibility: Visibility level
            
        Returns:
            Post ID or None if failed
        """
        url = f"{self.BASE_URL}/ugcPosts"
        
        payload = {
            "author": self.person_urn,
            "lifecycleState": "PUBLISHED",
            "specificContent": {
                "com.linkedin.ugc.ShareContent": {
                    "shareCommentary": {
                        "text": text
                    },
                    "shareMediaCategory": "IMAGE",
                    "media": [
                        {
                            "status": "READY",
                            "description": {
                                "text": image_description or text[:100]
                            },
                            "media": image_asset_urn,
                            "title": {
                                "text": image_title or "AI Update"
                            }
                        }
                    ]
                }
            },
            "visibility": {
                "com.linkedin.ugc.MemberNetworkVisibility": visibility
            }
        }
        
        return self._make_post_request(url, payload)
    
    def create_article_post(
        self,
        text: str,
        article_url: str,
        article_title: str = "",
        article_description: str = "",
        visibility: str = "PUBLIC"
    ) -> Optional[str]:
        """
        Create a post with an article link on LinkedIn
        
        Args:
            text: Post content
            article_url: URL of the article
            article_title: Title of the article
            article_description: Description of the article
            visibility: Visibility level
            
        Returns:
            Post ID or None if failed
        """
        url = f"{self.BASE_URL}/ugcPosts"
        
        payload = {
            "author": self.person_urn,
            "lifecycleState": "PUBLISHED",
            "specificContent": {
                "com.linkedin.ugc.ShareContent": {
                    "shareCommentary": {
                        "text": text
                    },
                    "shareMediaCategory": "ARTICLE",
                    "media": [
                        {
                            "status": "READY",
                            "description": {
                                "text": article_description or text[:100]
                            },
                            "originalUrl": article_url,
                            "title": {
                                "text": article_title or "Read More"
                            }
                        }
                    ]
                }
            },
            "visibility": {
                "com.linkedin.ugc.MemberNetworkVisibility": visibility
            }
        }
        
        return self._make_post_request(url, payload)
    
    def _make_post_request(self, url: str, payload: Dict) -> Optional[str]:
        """
        Make a POST request to LinkedIn API with retry logic
        
        Args:
            url: API endpoint URL
            payload: Request payload
            
        Returns:
            Post ID or None if failed
        """
        for attempt in range(self.MAX_RETRIES):
            try:
                response = requests.post(
                    url,
                    json=payload,
                    headers=self.headers,
                    timeout=30,
                    verify=False
                )
                
                if response.status_code == 201:
                    # Extract post ID from X-RestLi-Id header
                    post_id = response.headers.get('X-RestLi-Id')
                    logger.info(f"Post created successfully with ID: {post_id}")
                    return post_id
                
                elif response.status_code == 429:
                    # Rate limited
                    logger.warning(f"Rate limited, retrying in {self.RETRY_DELAY}s...")
                    time.sleep(self.RETRY_DELAY)
                    continue
                
                else:
                    logger.error(f"Error creating post: {response.status_code}")
                    logger.error(f"Response: {response.text}")
                    return None
            
            except requests.exceptions.RequestException as e:
                logger.error(f"Request error (attempt {attempt + 1}): {str(e)}")
                if attempt < self.MAX_RETRIES - 1:
                    time.sleep(self.RETRY_DELAY)
                    continue
                else:
                    return None
        
        return None
    
    def get_post_info(self, post_id: str) -> Optional[Dict]:
        """
        Retrieve information about a post
        
        Args:
            post_id: LinkedIn post ID
            
        Returns:
            Post information or None if failed
        """
        url = f"{self.BASE_URL}/ugcPosts/{post_id}"
        
        try:
            response = requests.get(
                url,
                headers=self.headers,
                timeout=30,
                verify=False
            )
            response.raise_for_status()
            
            return response.json()
        
        except Exception as e:
            logger.error(f"Error retrieving post info: {str(e)}")
            return None
