import os
import sys
from pathlib import Path
from dotenv import load_dotenv
from gemini_processor import GeminiImageProcessor

# Load environment variables
load_dotenv()

def test_gemini_only():
    """Test Gemini API without Google Drive"""
    
    print("=" * 60)
    print("Gemini Image Processor (Test Mode - No Drive Upload)")
    print("=" * 60)
    
    try:
        processor = GeminiImageProcessor()
    except Exception as e:
        print(f"Error initializing Gemini: {e}")
        print("\nMake sure GEMINI_API_KEY is set in your .env file")
        sys.exit(1)
    
    print("\nEnter image path:")
    image_path = input("> ").strip()
    
    if not os.path.exists(image_path):
        print(f"Error: Image not found: {image_path}")
        return
    
    print("\nEnter your prompt:")
    prompt = input("> ").strip()
    
    try:
        print("\nProcessing with Gemini AI...")
        response = processor.process_image(image_path, prompt)
        
        print("\n" + "=" * 60)
        print("GEMINI RESPONSE:")
        print("=" * 60)
        print(response)
        print("=" * 60)
        
        # Save to file
        output_dir = Path("output")
        output_dir.mkdir(exist_ok=True)
        
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = output_dir / f"gemini_response_{timestamp}.txt"
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(f"Image: {image_path}\n")
            f.write(f"Prompt: {prompt}\n")
            f.write(f"\nResponse:\n{response}")
        
        print(f"\nResponse saved to: {output_file}")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_gemini_only()
