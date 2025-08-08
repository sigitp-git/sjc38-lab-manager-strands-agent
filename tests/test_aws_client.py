"""Tests for the AWS client manager."""

import pytest
from unittest.mock import Mock, patch
from sjc38_lab_manager_strands_agent.aws_client import AWSClientManager


class TestAWSClientManager:
    """Test cases for AWSClientManager."""
    
    def test_init(self):
        """Test AWSClientManager initialization."""
        manager = AWSClientManager()
        assert manager._clients == {}
        assert manager._session is None
    
    @patch('boto3.Session')
    def test_get_session_success(self, mock_session_class):
        """Test successful session creation."""
        mock_session = Mock()
        mock_sts = Mock()
        mock_sts.get_caller_identity.return_value = {'Account': '123456789012'}
        mock_session.client.return_value = mock_sts
        mock_session_class.return_value = mock_session
        
        manager = AWSClientManager()
        session = manager.get_session()
        
        assert session == mock_session
        mock_sts.get_caller_identity.assert_called_once()
    
    @patch('boto3.Session')
    def test_get_session_no_credentials(self, mock_session_class):
        """Test session creation with no credentials."""
        from botocore.exceptions import NoCredentialsError
        
        mock_session = Mock()
        mock_sts = Mock()
        mock_sts.get_caller_identity.side_effect = NoCredentialsError()
        mock_session.client.return_value = mock_sts
        mock_session_class.return_value = mock_session
        
        manager = AWSClientManager()
        
        with pytest.raises(Exception, match="AWS credentials not configured"):
            manager.get_session()
    
    @patch('boto3.Session')
    def test_get_client(self, mock_session_class):
        """Test getting AWS service client."""
        mock_session = Mock()
        mock_client = Mock()
        mock_sts = Mock()
        mock_sts.get_caller_identity.return_value = {'Account': '123456789012'}
        
        mock_session.client.side_effect = lambda service, **kwargs: {
            'sts': mock_sts,
            'organizations': mock_client
        }.get(service, Mock())
        
        mock_session_class.return_value = mock_session
        
        manager = AWSClientManager()
        client = manager.get_client('organizations')
        
        assert client == mock_client
        # Test caching
        client2 = manager.get_client('organizations')
        assert client2 == mock_client
    
    @patch('boto3.Session')
    def test_get_account_id(self, mock_session_class):
        """Test getting AWS account ID."""
        mock_session = Mock()
        mock_sts = Mock()
        mock_sts.get_caller_identity.return_value = {'Account': '123456789012'}
        mock_session.client.return_value = mock_sts
        mock_session_class.return_value = mock_session
        
        manager = AWSClientManager()
        account_id = manager.get_account_id()
        
        assert account_id == '123456789012'
    
    @patch('boto3.Session')
    def test_get_current_region(self, mock_session_class):
        """Test getting current AWS region."""
        mock_session = Mock()
        mock_session.region_name = 'us-west-2'
        mock_sts = Mock()
        mock_sts.get_caller_identity.return_value = {'Account': '123456789012'}
        mock_session.client.return_value = mock_sts
        mock_session_class.return_value = mock_session
        
        manager = AWSClientManager()
        region = manager.get_current_region()
        
        assert region == 'us-west-2'