"""Unit tests for LinkedIn OAuth authentication"""
import unittest
from unittest.mock import Mock, patch, MagicMock
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from linkedin_api import LinkedInAuth


class TestLinkedInAuth(unittest.TestCase):
    """Test cases for LinkedInAuth class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.client_id = "test_client_id_12345"
        self.client_secret = "test_client_secret_67890"
        self.auth = LinkedInAuth(self.client_id, self.client_secret)
    
    def test_initialization(self):
        """Test LinkedIn auth initialization"""
        self.assertEqual(self.auth.client_id, self.client_id)
        self.assertEqual(self.auth.client_secret, self.client_secret)
        self.assertIsNotNone(self.auth.redirect_uri)
    
    def test_get_authorization_url(self):
        """Test authorization URL generation"""
        auth_url = self.auth.get_authorization_url()
        
        self.assertIn(self.auth.AUTH_URL, auth_url)
        self.assertIn(f'client_id={self.client_id}', auth_url)
        self.assertIn('scope=', auth_url)
        self.assertIn('w_member_social', auth_url)
    
    def test_get_authorization_url_with_state(self):
        """Test authorization URL with state parameter"""
        state = "random_state_123"
        auth_url = self.auth.get_authorization_url(state=state)
        
        self.assertIn(f'state={state}', auth_url)
    
    @patch('linkedin_api.requests.post')
    def test_get_access_token_success(self, mock_post):
        """Test successful access token retrieval"""
        # Mock successful response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'access_token': 'test_access_token_12345',
            'expires_in': 5184000,
            'token_type': 'Bearer'
        }
        mock_post.return_value = mock_response
        
        # Get token
        result = self.auth.get_access_token('test_auth_code')
        
        # Verify
        self.assertIsNotNone(result)
        self.assertEqual(result['access_token'], 'test_access_token_12345')
        self.assertEqual(result['expires_in'], 5184000)
        mock_post.assert_called_once()
    
    @patch('linkedin_api.requests.post')
    def test_get_access_token_failure(self, mock_post):
        """Test failed access token retrieval"""
        # Mock error response
        mock_response = Mock()
        mock_response.status_code = 400
        mock_response.text = "Invalid authorization code"
        mock_response.raise_for_status.side_effect = Exception("HTTP 400")
        mock_post.return_value = mock_response
        
        # Get token
        result = self.auth.get_access_token('invalid_code')
        
        # Verify
        self.assertIsNone(result)
    
    @patch('linkedin_api.requests.post')
    def test_refresh_access_token(self, mock_post):
        """Test token refresh"""
        # Mock successful response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'access_token': 'new_access_token_xyz',
            'expires_in': 5184000,
            'token_type': 'Bearer'
        }
        mock_post.return_value = mock_response
        
        # Refresh token
        result = self.auth.refresh_access_token('test_refresh_token')
        
        # Verify
        self.assertIsNotNone(result)
        self.assertEqual(result['access_token'], 'new_access_token_xyz')
    
    @patch('linkedin_api.requests.get')
    def test_get_person_urn_success(self, mock_get):
        """Test successful person URN retrieval"""
        # Mock successful response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'id': '8675309'
        }
        mock_get.return_value = mock_response
        
        # Get person URN
        person_urn = self.auth.get_person_urn('test_access_token')
        
        # Verify
        self.assertIsNotNone(person_urn)
        self.assertEqual(person_urn, 'urn:li:person:8675309')
    
    @patch('linkedin_api.requests.get')
    def test_get_person_urn_failure(self, mock_get):
        """Test failed person URN retrieval"""
        # Mock error response
        mock_response = Mock()
        mock_response.status_code = 401
        mock_response.raise_for_status.side_effect = Exception("HTTP 401")
        mock_get.return_value = mock_response
        
        # Get person URN
        person_urn = self.auth.get_person_urn('invalid_token')
        
        # Verify
        self.assertIsNone(person_urn)
    
    @patch.object(LinkedInAuth, 'get_access_token')
    @patch.object(LinkedInAuth, 'get_person_urn')
    def test_get_credentials_complete_flow(self, mock_get_urn, mock_get_token):
        """Test complete credential retrieval flow"""
        # Mock responses
        mock_get_token.return_value = {
            'access_token': 'test_token_123',
            'expires_in': 5184000
        }
        mock_get_urn.return_value = 'urn:li:person:123456'
        
        # Get credentials
        result = self.auth.get_credentials('test_auth_code')
        
        # Verify
        self.assertIsNotNone(result)
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0], 'test_token_123')
        self.assertEqual(result[1], 'urn:li:person:123456')
    
    @patch.object(LinkedInAuth, 'get_access_token')
    def test_get_credentials_token_failure(self, mock_get_token):
        """Test credential flow with token failure"""
        # Mock failure
        mock_get_token.return_value = None
        
        # Get credentials
        result = self.auth.get_credentials('test_auth_code')
        
        # Verify
        self.assertIsNone(result)


class TestLinkedInAuthEndpoints(unittest.TestCase):
    """Test LinkedIn endpoints configuration"""
    
    def test_endpoints_are_correct(self):
        """Test that endpoint URLs are correct"""
        auth = LinkedInAuth("dummy_id", "dummy_secret")
        
        self.assertEqual(
            auth.AUTH_URL,
            "https://www.linkedin.com/oauth/v2/authorization"
        )
        self.assertEqual(
            auth.TOKEN_URL,
            "https://www.linkedin.com/oauth/v2/accessToken"
        )
        self.assertEqual(
            auth.API_BASE_URL,
            "https://api.linkedin.com/v2"
        )


if __name__ == '__main__':
    unittest.main()
