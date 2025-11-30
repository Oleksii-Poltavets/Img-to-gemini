# Setup Instructions for Friends

## Quick Start

### Prerequisites
- Python 3.8 or higher installed
- Google account

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Get Gemini API Key
1. Visit https://makersuite.google.com/app/apikey
2. Click "Create API Key"
3. Copy the key

### Step 3: Set Up Google Drive Access
1. Go to https://console.cloud.google.com/
2. Create a new project (or select existing)
3. Enable "Google Drive API":
   - Click "APIs & Services" → "Library"
   - Search "Google Drive API" → Enable
4. Create OAuth Credentials:
   - Go to "APIs & Services" → "Credentials"
   - Click "Create Credentials" → "OAuth client ID"
   - Choose "Desktop app"
   - Download the JSON file
5. Rename downloaded file to `credentials.json`
6. Place it in this folder

### Step 4: Configure API Key
1. Copy `.env.example` to `.env`
2. Open `.env` and add your Gemini API key:
   ```
   GEMINI_API_KEY=your_actual_key_here
   ```

### Step 5: Add Yourself as Test User
Since the app is unverified:
1. Go to Google Cloud Console → "APIs & Services" → "OAuth consent screen"
2. Scroll to "Test users" section
3. Click "Add Users"
4. Enter your email address
5. Click "Save"

### Step 6: Run the App

**Single Image Processing:**
```bash
python main.py
```

**Batch Processing (Multiple Images):**
```bash
python batch_processor.py
```

### First Run
- A browser will open asking for Google Drive permissions
- Sign in and grant access
- The app will save your credentials for future use

## Usage Examples

### Single Image
1. Run `python main.py`
2. Enter image path (e.g., `photo.jpg` or `C:\Pictures\photo.jpg`)
3. Enter prompt (e.g., "make background white")
4. Optionally enter Google Drive folder ID
5. Wait for processing and upload

### Multiple Images
1. Run `python batch_processor.py`
2. Choose mode:
   - **Mode 1**: Process entire folder
   - **Mode 2**: Enter specific file paths
   - **Mode 3**: Use pattern (e.g., `*.jpg`)
3. Enter prompt (applied to all images)
4. Optionally enter Google Drive folder ID

## Example Prompts
- "make background white"
- "change to professional headshot"
- "make it sunny and bright"
- "change background to blue gradient"
- "improve lighting and make it professional"

## Troubleshooting

### "GEMINI_API_KEY not found"
- Make sure you created `.env` file (not `.env.example`)
- Check that the API key is correctly pasted

### "Credentials file not found"
- Download `credentials.json` from Google Cloud Console
- Place it in the same folder as the Python files

### "Access blocked" error
- Add your email as a test user in OAuth consent screen
- See Step 5 above

### Images not generating
- Some prompts may not work well
- Try being more specific in your description
- Check that you have API quota remaining

## Support
- Read the full README.md for detailed information
- Check Google AI and Google Drive API documentation
