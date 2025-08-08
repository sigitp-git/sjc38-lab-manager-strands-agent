"""Tests for the Organizations manager."""

import pytest
from unittest.mock import Mock, patch
from sjc38_lab_manager_strands_agent.organizations import OrganizationsManager
from sjc38_lab_manager_strands_agent.aws_client import AWSClientManager


class TestOrganizationsManager:
    """Test cases for OrganizationsManager."""
    
    @pytest.fixture
    def mock_aws_manager(self):
        """Create a mock AWS client manager."""
        return Mock(spec=AWSClientManager)
    
    @pytest.fixture
    def orgs_manager(self, mock_aws_manager):
        """Create an OrganizationsManager instance with mocked AWS client."""
        return OrganizationsManager(mock_aws_manager)
    
    def test_list_roots_success(self, orgs_manager, mock_aws_manager):
        """Test successful listing of roots."""
        mock_client = Mock()
        mock_client.list_roots.return_value = {
            'Roots': [
                {
                    'Id': 'r-test123',
                    'Arn': 'arn:aws:organizations::123456789012:root/o-test/r-test123',
                    'Name': 'Root'
                }
            ]
        }
        mock_aws_manager.get_client.return_value = mock_client
        
        roots = orgs_manager.list_roots()
        
        assert len(roots) == 1
        assert roots[0]['Id'] == 'r-test123'
        assert roots[0]['Name'] == 'Root'
        mock_aws_manager.get_client.assert_called_once_with('organizations')
    
    def test_list_organizational_units_success(self, orgs_manager, mock_aws_manager):
        """Test successful listing of organizational units."""
        mock_client = Mock()
        mock_client.list_organizational_units_for_parent.return_value = {
            'OrganizationalUnits': [
                {
                    'Id': 'ou-test123',
                    'Arn': 'arn:aws:organizations::123456789012:ou/o-test/ou-test123',
                    'Name': 'TestOU'
                }
            ]
        }
        mock_aws_manager.get_client.return_value = mock_client
        
        ous = orgs_manager.list_organizational_units('r-test123')
        
        assert len(ous) == 1
        assert ous[0]['Id'] == 'ou-test123'
        assert ous[0]['Name'] == 'TestOU'
        mock_client.list_organizational_units_for_parent.assert_called_once_with(ParentId='r-test123')
    
    def test_create_organizational_unit_success(self, orgs_manager, mock_aws_manager):
        """Test successful creation of organizational unit."""
        mock_client = Mock()
        mock_client.create_organizational_unit.return_value = {
            'OrganizationalUnit': {
                'Id': 'ou-new123',
                'Arn': 'arn:aws:organizations::123456789012:ou/o-test/ou-new123',
                'Name': 'NewOU'
            }
        }
        mock_aws_manager.get_client.return_value = mock_client
        
        ou = orgs_manager.create_organizational_unit('r-test123', 'NewOU')
        
        assert ou['Id'] == 'ou-new123'
        assert ou['Name'] == 'NewOU'
        mock_client.create_organizational_unit.assert_called_once_with(
            ParentId='r-test123',
            Name='NewOU'
        )
    
    def test_format_ou_list(self, orgs_manager):
        """Test formatting of OU list."""
        ous = [
            {
                'Id': 'ou-test123',
                'Arn': 'arn:aws:organizations::123456789012:ou/o-test/ou-test123',
                'Name': 'TestOU'
            }
        ]
        
        formatted = orgs_manager.format_ou_list(ous)
        
        assert 'TestOU' in formatted
        assert 'ou-test123' in formatted
        assert '📋 Organizational Units:' in formatted
    
    def test_format_ou_list_empty(self, orgs_manager):
        """Test formatting of empty OU list."""
        formatted = orgs_manager.format_ou_list([])
        assert formatted == "No organizational units found."