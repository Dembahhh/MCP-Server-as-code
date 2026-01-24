# src/auth.py
import os
from typing import Optional
from msal import ConfidentialClientApplication
import logging

logger = logging.getLogger(__name__)

class M365Auth:
    """Handle Microsoft 365 authentication using OAuth 2.0"""
    
    def __init__(self):
        # NEVER hardcode credentials - use environment variables
        self.client_id = os.getenv("AZURE_CLIENT_ID")
        self.client_secret = os.getenv("AZURE_CLIENT_SECRET")
        self.tenant_id = os.getenv("AZURE_TENANT_ID")
        
        if not all([self.client_id, self.client_secret, self.tenant_id]):
            raise ValueError("Missing required Azure AD credentials in environment")
        
        self.app = ConfidentialClientApplication(
            self.client_id,
            authority=f"https://login.microsoftonline.com/{self.tenant_id}",
            client_credential=self.client_secret
        )
    
   # async def get_access_token(self, scopes: list[str]) -> str:
    #    """Get OAuth access token for Microsoft Graph API"""
     #   try:
      #      result = self.app.acquire_token_silent(scopes, account=None)
            
       #     if not result:
        #        result = self.app.acquire_token_for_client(scopes=scopes)
            
         #   if "access_token" in result:
          #      logger.info("Access token acquired successfully")
           #     return result["access_token"]
            
            #raise Exception(f"Authentication failed: {result.get('error_description')}")
        
       # except Exception as e:
        #    logger.error(f"Token acquisition failed: {str(e)}")
         #   raise

    def get_access_token(self, scopes: list[str]) -> str:
        """Get OAuth access token for Microsoft Graph API"""
        try:
            result = self.app.acquire_token_silent(scopes, account=None)
            
            if not result:
                result = self.app.acquire_token_for_client(scopes=scopes)
            
            if "access_token" in result:
                logger.info("Access token acquired successfully")
                return result["access_token"]
            
            raise Exception(f"Authentication failed: {result.get('error_description')}")
        
        except Exception as e:
            logger.error(f"Token acquisition failed: {str(e)}")
            raise
    
    def _get_user_roles(self, user_id: str) -> list[str]:
        """Get user roles - placeholder implementation"""
        return []
    
    def validate_user_permissions(self, user_id: str, required_roles: list[str]) -> bool:
        """Implement RBAC - validate user has required permissions"""
        user_roles = self._get_user_roles(user_id)
        return any(role in user_roles for role in required_roles)