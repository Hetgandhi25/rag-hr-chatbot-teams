import os
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

class DefaultConfig:
    """ Bot Configuration """
    PORT = 3978

    # Secure: Load from environment
    APP_ID = os.getenv("APP_ID")
    APP_PASSWORD = os.getenv("APP_PASSWORD")

    # MultiTenant Configuration
    APP_TYPE = "MultiTenant"
    APP_TENANTID = os.getenv("APP_TENANT_ID")