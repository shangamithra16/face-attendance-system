from azure.storage.blob import BlobServiceClient
from config import AZURE_CONNECTION_STRING, AZURE_CONTAINER_NAME, BLOB_NAME

def upload_to_azure(file_path):
    try:
        print("☁️ Uploading to Azure...")

        service = BlobServiceClient.from_connection_string(AZURE_CONNECTION_STRING)

        container = service.get_container_client(AZURE_CONTAINER_NAME)

        try:
            container.create_container()
        except:
            pass

        blob = service.get_blob_client(
            container=AZURE_CONTAINER_NAME,
            blob=BLOB_NAME
        )

        with open(file_path, "rb") as data:
            blob.upload_blob(data, overwrite=True)

        print("☁️ Azure upload SUCCESS")

    except Exception as e:
        print("❌ Azure upload failed:", e)