import os
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()

api_key = os.getenv('GEMINI_API_KEY')
genai.configure(api_key=api_key)

# Check for image generation models
print("Checking for image generation capabilities...")
print("=" * 60)

for model in genai.list_models():
    if 'image' in model.name.lower() and 'generateContent' in model.supported_generation_methods:
        print(f"\nModel: {model.name}")
        print(f"Supported methods: {model.supported_generation_methods}")
        print(f"Input tokens: {model.input_token_limit}")
        print(f"Output tokens: {model.output_token_limit}")

print("\n" + "=" * 60)
print("\nChecking genai module attributes:")
print(dir(genai))
