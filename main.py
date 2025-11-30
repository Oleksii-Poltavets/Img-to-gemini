import os
import sys
from pathlib import Path
from datetime import datetime
from gemini_processor import GeminiImageProcessor
from drive_uploader import GoogleDriveUploader

class ImageToGeminiApp:
    """Main application that integrates Gemini API and Google Drive"""
    
    def __init__(self):
        """Initialize the application with Gemini and Drive components"""
        self.gemini = GeminiImageProcessor()
        self.drive = GoogleDriveUploader()
        self.output_dir = Path("output")
        self.output_dir.mkdir(exist_ok=True)
    
    def process_and_upload(self, image_path: str, prompt: str, 
                          drive_folder_id: str = None) -> dict:
        """
        Complete workflow: process image with Gemini and upload to Google Drive
        
        Args:
            image_path: Path to the input image
            prompt: Text prompt for Gemini processing
            drive_folder_id: Optional Google Drive folder ID for upload
            
        Returns:
            Dictionary with Gemini response and Drive upload info
        """
        try:
            print(f"\n{'='*60}")
            print(f"Processing image: {image_path}")
            print(f"Prompt: {prompt}")
            print(f"{'='*60}\n")
            
            # Step 1: Generate modified image with Gemini
            print("Step 1: Generating modified image with Gemini API...")
            print("(This analyzes your image and recreates it with your changes)")
            result = self.gemini.process_image(image_path, prompt)
            modified_image_path = result['output_path']
            analysis_path = result.get('analysis_path', '')
            print(f"\n✓ Modified image saved to: {modified_image_path}\n")
            
            # Step 2: Save summary metadata
            print("Step 2: Saving processing summary...")
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            summary_file = self.output_dir / f"summary_{timestamp}.txt"
            
            with open(summary_file, 'w', encoding='utf-8') as f:
                f.write(f"Original Image: {image_path}\n")
                f.write(f"Modified Image: {modified_image_path}\n")
                f.write(f"Your Request: {prompt}\n")
                f.write(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Analysis File: {analysis_path}\n")
            
            print(f"Summary saved to: {summary_file}")
            
            # Step 3: Upload modified image to Google Drive
            print("\nStep 3: Uploading modified image to Google Drive...")
            image_upload = self.drive.upload_file(
                file_path=modified_image_path,
                folder_id=drive_folder_id,
                file_name=f"modified_{timestamp}_{Path(image_path).stem}.png"
            )
            
            # Step 4: Upload summary to Google Drive
            print("\nStep 4: Uploading summary to Google Drive...")
            summary_upload = self.drive.upload_file(
                file_path=str(summary_file),
                folder_id=drive_folder_id
            )
            
            print(f"\n{'='*60}")
            print("Process completed successfully!")
            print(f"{'='*60}\n")
            
            return {
                'modified_image_path': modified_image_path,
                'summary_file': str(summary_file),
                'analysis_path': analysis_path,
                'image_drive_link': image_upload.get('webViewLink'),
                'summary_drive_link': summary_upload.get('webViewLink'),
                'image_drive_id': image_upload.get('id'),
                'summary_drive_id': summary_upload.get('id')
            }
            
        except Exception as e:
            print(f"\nError in process_and_upload: {str(e)}")
            raise


def main():
    """Main entry point for the application"""
    print("=" * 60)
    print("Image to Gemini & Google Drive Uploader")
    print("=" * 60)
    
    # Initialize app
    try:
        app = ImageToGeminiApp()
    except Exception as e:
        print(f"Error initializing app: {e}")
        print("\nMake sure you have:")
        print("1. Created a .env file with GEMINI_API_KEY")
        print("2. Downloaded credentials.json from Google Cloud Console")
        sys.exit(1)
    
    # Interactive mode
    print("\nEnter image path (or 'quit' to exit):")
    image_path = input("> ").strip()
    
    if image_path.lower() == 'quit':
        return
    
    if not os.path.exists(image_path):
        print(f"Error: Image file not found: {image_path}")
        return
    
    print("\nEnter your prompt for Gemini:")
    prompt = input("> ").strip()
    
    if not prompt:
        print("Error: Prompt cannot be empty")
        return
    
    print("\nEnter Google Drive folder ID (optional, press Enter to skip):")
    folder_id = input("> ").strip()
    folder_id = folder_id if folder_id else None
    
    # Process and upload
    try:
        result = app.process_and_upload(image_path, prompt, folder_id)
        
        print("\n" + "=" * 60)
        print("RESULTS")
        print("=" * 60)
        print(f"\n✓ Modified image saved locally: {result['modified_image_path']}")
        print(f"✓ Summary file: {result['summary_file']}")
        print(f"\n✓ Modified Image on Google Drive: {result['image_drive_link']}")
        print(f"✓ Summary on Google Drive: {result['summary_drive_link']}")
        print("\n" + "=" * 60)
        
    except Exception as e:
        print(f"\nFailed to process: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
