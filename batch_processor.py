import os
import sys
from pathlib import Path
from datetime import datetime
from gemini_processor import GeminiImageProcessor
from drive_uploader import GoogleDriveUploader
import glob

class BatchImageProcessor:
    """Process multiple images at once with Gemini and upload to Google Drive"""
    
    def __init__(self):
        """Initialize the application with Gemini and Drive components"""
        self.gemini = GeminiImageProcessor()
        self.drive = GoogleDriveUploader()
        self.output_dir = Path("output")
        self.output_dir.mkdir(exist_ok=True)
    
    def process_multiple_images(self, image_paths: list, prompt: str, 
                                drive_folder_id: str = None) -> list:
        """
        Process multiple images with the same prompt
        
        Args:
            image_paths: List of paths to input images
            prompt: Text prompt for modification (same for all images)
            drive_folder_id: Optional Google Drive folder ID
            
        Returns:
            List of results for each processed image
        """
        results = []
        total = len(image_paths)
        
        print(f"\n{'='*60}")
        print(f"BATCH PROCESSING: {total} images")
        print(f"Prompt: {prompt}")
        print(f"{'='*60}\n")
        
        for idx, image_path in enumerate(image_paths, 1):
            print(f"\n[{idx}/{total}] Processing: {Path(image_path).name}")
            print(f"{'-'*60}")
            
            try:
                # Generate modified image
                print("  → Analyzing and generating modified image...")
                result = self.gemini.process_image(image_path, prompt)
                modified_image_path = result['output_path']
                print(f"  ✓ Modified image: {modified_image_path}")
                
                # Create summary
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                summary_file = self.output_dir / f"summary_{timestamp}.txt"
                
                with open(summary_file, 'w', encoding='utf-8') as f:
                    f.write(f"Batch Processing [{idx}/{total}]\n")
                    f.write(f"Original Image: {image_path}\n")
                    f.write(f"Modified Image: {modified_image_path}\n")
                    f.write(f"Prompt: {prompt}\n")
                    f.write(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                
                # Upload to Google Drive
                print("  → Uploading to Google Drive...")
                image_upload = self.drive.upload_file(
                    file_path=modified_image_path,
                    folder_id=drive_folder_id,
                    file_name=f"modified_{timestamp}_{Path(image_path).stem}.png"
                )
                
                summary_upload = self.drive.upload_file(
                    file_path=str(summary_file),
                    folder_id=drive_folder_id
                )
                
                result_data = {
                    'success': True,
                    'original': image_path,
                    'modified': modified_image_path,
                    'summary': str(summary_file),
                    'drive_link': image_upload.get('webViewLink'),
                    'summary_link': summary_upload.get('webViewLink')
                }
                
                results.append(result_data)
                print(f"  ✓ Complete! Drive link: {image_upload.get('webViewLink')}\n")
                
            except Exception as e:
                print(f"  ✗ Error: {str(e)}\n")
                results.append({
                    'success': False,
                    'original': image_path,
                    'error': str(e)
                })
        
        return results


def main():
    """Main entry point for batch processing"""
    print("=" * 60)
    print("Batch Image Processor - Gemini & Google Drive")
    print("=" * 60)
    
    # Initialize app
    try:
        app = BatchImageProcessor()
    except Exception as e:
        print(f"Error initializing app: {e}")
        sys.exit(1)
    
    # Get processing mode
    print("\nChoose processing mode:")
    print("1. Process multiple files from a folder")
    print("2. Process specific files (enter paths)")
    print("3. Process files matching a pattern (e.g., *.jpg)")
    
    mode = input("\nEnter choice (1-3): ").strip()
    
    image_paths = []
    
    if mode == "1":
        # Process all images in a folder
        folder_path = input("\nEnter folder path: ").strip()
        if not os.path.exists(folder_path):
            print(f"Error: Folder not found: {folder_path}")
            return
        
        # Use case-insensitive pattern matching for Windows
        all_files = os.listdir(folder_path)
        image_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.bmp'}
        
        for filename in all_files:
            file_ext = os.path.splitext(filename)[1].lower()
            if file_ext in image_extensions:
                image_paths.append(os.path.join(folder_path, filename))
        
        if not image_paths:
            print("No images found in folder!")
            return
        
        print(f"\nFound {len(image_paths)} images")
        
    elif mode == "2":
        # Process specific files
        print("\nEnter image paths (one per line, press Enter twice when done):")
        while True:
            path = input("> ").strip()
            if not path:
                break
            if os.path.exists(path):
                image_paths.append(path)
            else:
                print(f"  Warning: File not found: {path}")
        
        if not image_paths:
            print("No valid images provided!")
            return
            
    elif mode == "3":
        # Process files matching pattern
        pattern = input("\nEnter file pattern (e.g., images/*.jpg): ").strip()
        image_paths = glob.glob(pattern)
        
        if not image_paths:
            print("No images matched the pattern!")
            return
        
        print(f"\nFound {len(image_paths)} images")
    
    else:
        print("Invalid choice!")
        return
    
    # Get prompt (same for all images)
    print(f"\nEnter prompt to apply to all {len(image_paths)} images:")
    prompt = input("> ").strip()
    
    if not prompt:
        print("Error: Prompt cannot be empty")
        return
    
    # Get Drive folder ID (optional)
    print("\nEnter Google Drive folder ID (optional, press Enter to skip):")
    folder_id = input("> ").strip()
    folder_id = folder_id if folder_id else None
    
    # Process all images
    print(f"\nStarting batch processing...")
    results = app.process_multiple_images(image_paths, prompt, folder_id)
    
    # Print summary
    print("\n" + "=" * 60)
    print("BATCH PROCESSING COMPLETE")
    print("=" * 60)
    
    successful = [r for r in results if r.get('success')]
    failed = [r for r in results if not r.get('success')]
    
    print(f"\n✓ Successful: {len(successful)}")
    print(f"✗ Failed: {len(failed)}")
    
    if successful:
        print("\n✓ Successfully processed images:")
        for r in successful:
            print(f"  • {Path(r['original']).name}")
            print(f"    Modified: {r['modified']}")
            print(f"    Drive: {r['drive_link']}")
    
    if failed:
        print("\n✗ Failed images:")
        for r in failed:
            print(f"  • {Path(r['original']).name}: {r['error']}")
    
    print("\n" + "=" * 60)


if __name__ == "__main__":
    main()
