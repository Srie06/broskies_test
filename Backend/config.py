import os
from dotenv import load_dotenv

# This looks for the .env file and loads the variables
load_dotenv()

class Settings:
    GITHUB_CLIENT_ID: str = os.getenv("GITHUB_CLIENT_ID")
    GITHUB_CLIENT_SECRET: str = os.getenv("GITHUB_CLIENT_SECRET")
    GITHUB_PUBLIC_TOKEN: str = os.getenv("GITHUB_PUBLIC_TOKEN", "")  # Optional fallback token
    MONGO_URI: str = os.getenv("MONGO_URI")
    SECRET_KEY: str = os.getenv("SECRET_KEY")

settings = Settings()