# Image to Gemini & Google Drive Uploader

A Python application that processes images using Google's Gemini AI API and automatically uploads the results to Google Drive.

## Features

- 📸 Upload and process images with Gemini AI
- 🤖 Custom prompts for image analysis and manipulation
- ☁️ Automatic upload to Google Drive
- 💾 Save Gemini responses locally and to Drive
- 🔐 Secure OAuth 2.0 authentication

## Prerequisites

- Python 3.8 or higher
- Google Cloud Console account
- Gemini API access

## Setup Instructions

### 1. Clone or Download the Project

```bash
cd Img-to-gemini
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Get Gemini API Key

1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a new API key
3. Copy the API key

### 4. Set Up Google Drive API

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable the Google Drive API:
   - Go to "APIs & Services" > "Library"
   - Search for "Google Drive API"
   - Click "Enable"
4. Create OAuth 2.0 credentials:
   - Go to "APIs & Services" > "Credentials"
   - Click "Create Credentials" > "OAuth client ID"
   - Choose "Desktop app" as application type
   - Download the credentials JSON file
5. Rename the downloaded file to `credentials.json`
6. Place `credentials.json` in the project root directory

### 5. Configure Environment Variables

1. Copy the example environment file:
   ```bash
   copy .env.example .env
   ```

2. Edit `.env` and add your Gemini API key:
   ```
   GEMINI_API_KEY=your_actual_api_key_here
   ```

## Usage

### Basic Usage

Run the main application:

```bash
python main.py
```

Follow the interactive prompts:
1. Enter the path to your image
2. Enter your prompt for Gemini (e.g., "Describe this image in detail")
3. Optionally enter a Google Drive folder ID (or press Enter to skip)

### Programmatic Usage

```python
from main import ImageToGeminiApp

# Initialize the app
app = ImageToGeminiApp()

# Process and upload
result = app.process_and_upload(
    image_path="path/to/your/image.jpg",
    prompt="Analyze this image and describe its contents",
    drive_folder_id="your_folder_id"  # Optional
)

print(f"Image on Drive: {result['image_drive_link']}")
print(f"Response: {result['gemini_response']}")
```

### Using Individual Components

#### Gemini Processor Only

```python
from gemini_processor import GeminiImageProcessor

processor = GeminiImageProcessor()
response = processor.process_image("image.jpg", "Describe this image")
print(response)
```

#### Google Drive Uploader Only

```python
from drive_uploader import GoogleDriveUploader

uploader = GoogleDriveUploader()
result = uploader.upload_file("file.jpg", folder_id="optional_folder_id")
print(f"View at: {result['webViewLink']}")
```

## Project Structure

```
Img-to-gemini/
├── main.py                 # Main application entry point
├── gemini_processor.py     # Gemini API integration
├── drive_uploader.py       # Google Drive upload functionality
├── requirements.txt        # Python dependencies
├── .env                    # Environment variables (create from .env.example)
├── .env.example           # Example environment file
├── .gitignore             # Git ignore rules
├── credentials.json       # Google OAuth credentials (download from Cloud Console)
├── token.pickle          # OAuth token (auto-generated on first run)
├── output/               # Local output directory (auto-created)
└── README.md             # This file
```

## How It Works

1. **Image Upload**: You provide an image file and a text prompt
2. **Gemini Processing**: The image is sent to Gemini AI API with your prompt
3. **Response Generation**: Gemini analyzes the image and generates a response
4. **Local Save**: The response is saved to a text file locally
5. **Drive Upload**: Both the original image and response file are uploaded to Google Drive
6. **Results**: You receive links to view the files on Google Drive

## Authentication

### First Run

On the first run, a browser window will open asking you to:
1. Sign in to your Google account
2. Grant permissions to the application
3. The authentication token will be saved as `token.pickle`

Subsequent runs will use the saved token automatically.

## Troubleshooting

### "GEMINI_API_KEY not found"
- Make sure you created a `.env` file from `.env.example`
- Verify your API key is correctly set in the `.env` file

### "Credentials file not found"
- Download `credentials.json` from Google Cloud Console
- Place it in the project root directory

### "File not found" errors
- Use absolute paths or ensure you're running from the project directory
- Check that the image file exists and is accessible

### OAuth/Authentication Issues
- Delete `token.pickle` and re-authenticate
- Verify your OAuth credentials in Google Cloud Console
- Make sure the Google Drive API is enabled

## API Rate Limits

- **Gemini API**: Check your quota at [Google AI Studio](https://makersuite.google.com/)
- **Google Drive API**: Default quota is sufficient for most use cases

## Security Notes

- Never commit `.env` or `credentials.json` to version control
- The `.gitignore` file is configured to exclude sensitive files
- Keep your API keys and credentials secure

## Example Prompts

- "Describe this image in detail"
- "What objects can you identify in this image?"
- "Analyze the colors and composition of this image"
- "What is the mood or atmosphere of this image?"
- "Extract any text visible in this image"

## License

This project is provided as-is for educational and development purposes.

## Support

For issues related to:
- **Gemini API**: [Google AI Documentation](https://ai.google.dev/docs)
- **Google Drive API**: [Drive API Documentation](https://developers.google.com/drive)
