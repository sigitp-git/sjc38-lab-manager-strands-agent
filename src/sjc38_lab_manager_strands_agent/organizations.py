"""AWS Organizations management functions."""

import logging
from typing import Dict, List, Optional, Any

from botocore.exceptions import ClientError
from .aws_client import AWSClientManager

logger = logging.getLogger(__name__)


class OrganizationsManager:
    """Manages AWS Organizations operations."""
    
    def __init__(self, aws_manager: AWSClientManager):
        self.aws_manager = aws_manager
    
    def list_roots(self) -> List[Dict[str, Any]]:
        """List all roots in the organization."""
        try:
            orgs_client = self.aws_manager.get_client('organizations')
            response = orgs_client.list_roots()
            return response['Roots']
        except ClientError as e:
            logger.error(f"Failed to list roots: {e}")
            raise
    
    def list_organizational_units(self, parent_id: str) -> List[Dict[str, Any]]:
        """List organizational units under a parent."""
        try:
            orgs_client = self.aws_manager.get_client('organizations')
            response = orgs_client.list_organizational_units_for_parent(ParentId=parent_id)
            return response['OrganizationalUnits']
        except ClientError as e:
            logger.error(f"Failed to list OUs for parent {parent_id}: {e}")
            raise
    
    def create_organizational_unit(
        self, 
        parent_id: str, 
        name: str, 
        tags: Optional[List[Dict[str, str]]] = None
    ) -> Dict[str, Any]:
        """Create a new organizational unit."""
        try:
            orgs_client = self.aws_manager.get_client('organizations')
            
            create_params = {
                'ParentId': parent_id,
                'Name': name
            }
            
            if tags:
                create_params['Tags'] = tags
            
            response = orgs_client.create_organizational_unit(**create_params)
            logger.info(f"Created OU '{name}' with ID: {response['OrganizationalUnit']['Id']}")
            return response['OrganizationalUnit']
        except ClientError as e:
            logger.error(f"Failed to create OU '{name}': {e}")
            raise
    
    def describe_organizational_unit(self, ou_id: str) -> Dict[str, Any]:
        """Get details of an organizational unit."""
        try:
            orgs_client = self.aws_manager.get_client('organizations')
            response = orgs_client.describe_organizational_unit(OrganizationalUnitId=ou_id)
            return response['OrganizationalUnit']
        except ClientError as e:
            logger.error(f"Failed to describe OU {ou_id}: {e}")
            raise
    
    def get_all_organizational_units(self) -> List[Dict[str, Any]]:
        """Get all organizational units in the organization."""
        all_ous = []
        
        # Get roots first
        roots = self.list_roots()
        
        # For each root, get all OUs
        for root in roots:
            root_id = root['Id']
            ous = self.list_organizational_units(root_id)
            all_ous.extend(ous)
            
            # Recursively get OUs under each OU (if any)
            for ou in ous:
                try:
                    sub_ous = self.list_organizational_units(ou['Id'])
                    all_ous.extend(sub_ous)
                except ClientError:
                    # Some OUs might not have sub-OUs, which is fine
                    pass
        
        return all_ous
    
    def format_ou_list(self, ous: List[Dict[str, Any]]) -> str:
        """Format a list of OUs for display."""
        if not ous:
            return "No organizational units found."
        
        formatted = "📋 Organizational Units:\n\n"
        for i, ou in enumerate(ous, 1):
            formatted += f"{i}. **{ou['Name']}**\n"
            formatted += f"   - ID: `{ou['Id']}`\n"
            formatted += f"   - ARN: `{ou['Arn']}`\n\n"
        
        return formatted