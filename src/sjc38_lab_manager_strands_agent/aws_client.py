"""AWS client management for the Strands agent."""

import logging
from typing import Dict, Optional

import boto3
from botocore.exceptions import ClientError, NoCredentialsError

logger = logging.getLogger(__name__)


class AWSClientManager:
    """Manages AWS service clients with proper error handling."""
    
    def __init__(self):
        self._clients: Dict[str, boto3.client] = {}
        self._session: Optional[boto3.Session] = None
    
    def get_session(self) -> boto3.Session:
        """Get or create a boto3 session."""
        if self._session is None:
            try:
                self._session = boto3.Session()
                # Test credentials
                sts = self._session.client('sts')
                identity = sts.get_caller_identity()
                logger.info(f"AWS session initialized for account: {identity.get('Account')}")
            except NoCredentialsError:
                raise Exception("AWS credentials not configured. Please set up AWS credentials.")
            except Exception as e:
                raise Exception(f"Failed to initialize AWS session: {str(e)}")
        return self._session
    
    def get_client(self, service_name: str, region: Optional[str] = None):
        """Get an AWS service client."""
        key = f"{service_name}_{region or 'default'}"
        if key not in self._clients:
            session = self.get_session()
            self._clients[key] = session.client(service_name, region_name=region)
            logger.debug(f"Created {service_name} client for region {region or 'default'}")
        return self._clients[key]
    
    def get_account_id(self) -> str:
        """Get the current AWS account ID."""
        sts = self.get_client('sts')
        return sts.get_caller_identity()['Account']
    
    def get_current_region(self) -> str:
        """Get the current AWS region."""
        session = self.get_session()
        return session.region_name or 'us-east-1'