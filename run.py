#!/usr/bin/env python3
"""
Simple startup script for the LinkedIn Job Recommendations Flask application.
Run this file to start the application.
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Check if Gemini API key is set

'''
if not os.getenv('GEMINI_API_KEY') or os.getenv('GEMINI_API_KEY') == 'your_gemini_api_key_here':
    print("❌ Error: Gemini API key not configured!")
    print("\nPlease follow these steps:")
    print("1. Get your API key from: https://aistudio.google.com/")
    print("2. Edit the .env file and replace 'your_gemini_api_key_here' with your actual key")
    print("3. Run this script again")
    sys.exit(1)
'''

# Check if required packages are installed
try:
    import flask
    import google.generativeai
    import PyPDF2
    import docx
    import requests
    print("✅ All required packages are installed")
except ImportError as e:
    print(f"❌ Missing required package: {e}")
    print("\nPlease install dependencies:")
    print("pip install -r requirements.txt")
    sys.exit(1)

# Start the application
if __name__ == "__main__":
    print("🚀 Starting LinkedIn Job Recommendations Application...")
    print("📱 Open your browser and go to: http://localhost:5000")
    print("🛑 Press Ctrl+C to stop the application")
    print("-" * 50)
    
    try:
        from main import app
        app.run(debug=True, host='0.0.0.0', port=5000)
    except KeyboardInterrupt:
        print("\n👋 Application stopped by user")
    except Exception as e:
        print(f"\n❌ Error starting application: {e}")
        sys.exit(1)
