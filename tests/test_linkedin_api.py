"""Unit tests for LinkedIn API integration"""
import unittest
from unittest.mock import Mock, patch, MagicMock
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from linkedin_api import LinkedInAPI


class TestLinkedInAPI(unittest.TestCase):
    """Test cases for LinkedInAPI class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.access_token = "test_token_12345"
        self.person_urn = "urn:li:person:123456789"
        self.api = LinkedInAPI(self.access_token, self.person_urn)
    
    def test_initialization(self):
        """Test API initialization"""
        self.assertEqual(self.api.access_token, self.access_token)
        self.assertEqual(self.api.person_urn, self.person_urn)
        self.assertIn('Authorization', self.api.headers)
    
    def test_headers_contains_auth_token(self):
        """Test that headers contain authorization token"""
        self.assertEqual(
            self.api.headers['Authorization'],
            f'Bearer {self.access_token}'
        )
    
    def test_headers_contains_protocol_version(self):
        """Test that headers contain required protocol version"""
        self.assertEqual(
            self.api.headers['X-Restli-Protocol-Version'],
            '2.0.0'
        )
    
    @patch('linkedin_api.requests.post')
    def test_create_text_post(self, mock_post):
        """Test creating a text post"""
        # Mock successful response
        mock_response = Mock()
        mock_response.status_code = 201
        mock_response.headers = {'X-RestLi-Id': 'test_post_id_123'}
        mock_post.return_value = mock_response
        
        # Create post
        post_id = self.api.create_text_post("Test post content")
        
        # Verify
        self.assertEqual(post_id, 'test_post_id_123')
        mock_post.assert_called_once()
    
    @patch('linkedin_api.requests.post')
    def test_create_text_post_failure(self, mock_post):
        """Test failed text post creation"""
        # Mock error response
        mock_response = Mock()
        mock_response.status_code = 400
        mock_response.text = "Bad request"
        mock_post.return_value = mock_response
        
        # Create post
        post_id = self.api.create_text_post("Test post content")
        
        # Verify
        self.assertIsNone(post_id)


class TestLinkedInAPIIntegration(unittest.TestCase):
    """Integration tests for LinkedIn API"""
    
    def setUp(self):
        """Set up for integration tests"""
        self.access_token = "test_token"
        self.person_urn = "urn:li:person:123"
        self.api = LinkedInAPI(self.access_token, self.person_urn)
    
    def test_base_url_format(self):
        """Test that base URL is correctly formatted"""
        self.assertEqual(
            self.api.BASE_URL,
            "https://api.linkedin.com/v2"
        )
    
    def test_max_retries_configuration(self):
        """Test max retries is set correctly"""
        self.assertEqual(self.api.MAX_RETRIES, 3)


if __name__ == '__main__':
    unittest.main()
