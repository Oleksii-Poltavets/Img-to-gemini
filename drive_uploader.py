import os
import io
from pathlib import Path
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload, MediaIoBaseUpload
import pickle

# If modifying these scopes, delete the file token.pickle
SCOPES = ['https://www.googleapis.com/auth/drive.file']

class GoogleDriveUploader:
    """Handle uploading files to Google Drive"""
    
    def __init__(self, credentials_file='credentials.json'):
        """
        Initialize Google Drive API client
        
        Args:
            credentials_file: Path to the OAuth 2.0 credentials JSON file
        """
        self.credentials_file = credentials_file
        self.service = self._authenticate()
    
    def _authenticate(self):
        """
        Authenticate with Google Drive API
        
        Returns:
            Google Drive API service object
        """
        creds = None
        token_file = 'token.pickle'
        
        # Load saved credentials if they exist
        if os.path.exists(token_file):
            with open(token_file, 'rb') as token:
                creds = pickle.load(token)
        
        # If no valid credentials, let user log in
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                if not os.path.exists(self.credentials_file):
                    raise FileNotFoundError(
                        f"Credentials file '{self.credentials_file}' not found. "
                        "Please download it from Google Cloud Console."
                    )
                
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.credentials_file, SCOPES
                )
                creds = flow.run_local_server(port=0)
            
            # Save credentials for next run
            with open(token_file, 'wb') as token:
                pickle.dump(creds, token)
        
        return build('drive', 'v3', credentials=creds)
    
    def upload_file(self, file_path: str, folder_id: str = None, file_name: str = None) -> dict:
        """
        Upload a file to Google Drive
        
        Args:
            file_path: Path to the file to upload
            folder_id: Optional Google Drive folder ID to upload to
            file_name: Optional custom name for the file in Drive
            
        Returns:
            Dictionary with file metadata including file ID and webViewLink
        """
        try:
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"File not found: {file_path}")
            
            # Use original filename if not specified
            if not file_name:
                file_name = Path(file_path).name
            
            # Prepare file metadata
            file_metadata = {'name': file_name}
            
            # Add parent folder if specified
            if folder_id:
                file_metadata['parents'] = [folder_id]
            
            # Determine MIME type based on file extension
            mime_types = {
                '.jpg': 'image/jpeg',
                '.jpeg': 'image/jpeg',
                '.png': 'image/png',
                '.gif': 'image/gif',
                '.bmp': 'image/bmp',
                '.txt': 'text/plain',
                '.pdf': 'application/pdf',
                '.json': 'application/json',
            }
            
            file_ext = Path(file_path).suffix.lower()
            mime_type = mime_types.get(file_ext, 'application/octet-stream')
            
            # Upload file
            media = MediaFileUpload(file_path, mimetype=mime_type, resumable=True)
            
            file = self.service.files().create(
                body=file_metadata,
                media_body=media,
                fields='id, name, webViewLink, webContentLink'
            ).execute()
            
            print(f"File uploaded successfully!")
            print(f"File ID: {file.get('id')}")
            print(f"View Link: {file.get('webViewLink')}")
            
            return file
            
        except Exception as e:
            raise Exception(f"Error uploading file to Google Drive: {str(e)}")
    
    def upload_bytes(self, file_bytes: bytes, file_name: str, mime_type: str = 'image/jpeg', 
                     folder_id: str = None) -> dict:
        """
        Upload file from bytes to Google Drive
        
        Args:
            file_bytes: File content as bytes
            file_name: Name for the file in Drive
            mime_type: MIME type of the file
            folder_id: Optional Google Drive folder ID
            
        Returns:
            Dictionary with file metadata
        """
        try:
            file_metadata = {'name': file_name}
            
            if folder_id:
                file_metadata['parents'] = [folder_id]
            
            media = MediaIoBaseUpload(
                io.BytesIO(file_bytes),
                mimetype=mime_type,
                resumable=True
            )
            
            file = self.service.files().create(
                body=file_metadata,
                media_body=media,
                fields='id, name, webViewLink, webContentLink'
            ).execute()
            
            print(f"File uploaded successfully!")
            print(f"File ID: {file.get('id')}")
            print(f"View Link: {file.get('webViewLink')}")
            
            return file
            
        except Exception as e:
            raise Exception(f"Error uploading bytes to Google Drive: {str(e)}")
    
    def create_folder(self, folder_name: str, parent_folder_id: str = None) -> str:
        """
        Create a folder in Google Drive
        
        Args:
            folder_name: Name of the folder to create
            parent_folder_id: Optional parent folder ID
            
        Returns:
            Folder ID
        """
        try:
            file_metadata = {
                'name': folder_name,
                'mimeType': 'application/vnd.google-apps.folder'
            }
            
            if parent_folder_id:
                file_metadata['parents'] = [parent_folder_id]
            
            folder = self.service.files().create(
                body=file_metadata,
                fields='id, name'
            ).execute()
            
            print(f"Folder created: {folder.get('name')} (ID: {folder.get('id')})")
            return folder.get('id')
            
        except Exception as e:
            raise Exception(f"Error creating folder: {str(e)}")


if __name__ == "__main__":
    # Example usage
    uploader = GoogleDriveUploader()
    
    # Upload a file
    try:
        result = uploader.upload_file('test_image.jpg')
        print(f"Upload successful: {result}")
    except Exception as e:
        print(f"Error: {e}")
