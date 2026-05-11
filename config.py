from dotenv import load_dotenv
import os

load_dotenv()

AZURE_CONNECTION_STRING = os.getenv("AZURE_CONNECTION_STRING")
AZURE_CONTAINER_NAME = os.getenv("AZURE_CONTAINER_NAME")
BLOB_NAME = os.getenv("BLOB_NAME")