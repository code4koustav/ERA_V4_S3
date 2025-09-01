# LinkedIn Job Recommendations - Powered by Gemini AI

A Flask web application that uses Google's Gemini AI to provide personalized LinkedIn job recommendations based on resume analysis or manual criteria input.

## Features

### 🚀 **Two Search Options:**

1. **Resume Upload & Analysis**
   - Upload PDF, DOCX, DOC, or TXT resumes
   - AI-powered analysis to extract skills, experience, and location
   - Automatic job recommendation generation

2. **Manual Criteria Search**
   - Specify location, experience level, and skills
   - Get personalized job search queries and strategies

### 🤖 **AI-Powered Features:**
- **Gemini AI Integration**: Advanced resume parsing and job matching
- **Smart Analysis**: Extracts technical skills, experience level, and preferences
- **Personalized Recommendations**: Generates specific LinkedIn search queries
- **Search Strategies**: Provides actionable tips for job hunting

### 🎨 **Modern UI/UX:**
- Responsive design with Bootstrap 5
- Drag & drop file upload
- Beautiful gradient backgrounds
- Interactive hover effects
- Mobile-friendly interface

## Prerequisites

- Python 3.12 or higher
- Gemini AI API key from Google AI Studio
- Internet connection for LinkedIn job searches

## Installation

### 1. Clone or Download the Project
```bash
# If using git
git clone <repository-url>
cd web_application

# Or simply download and extract the files
```

### 2. Install Dependencies
```bash
# Using pip
pip install -r requirements.txt

# Or install manually
pip install flask google-generativeai python-dotenv PyPDF2 python-docx requests beautifulsoup4 lxml
```

### 3. Set Up Environment Variables
Create a `.env` file in the project root:
```env
# Gemini API Configuration
GEMINI_API_KEY=your_actual_gemini_api_key_here

# Flask Configuration
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=your_secret_key_here_change_this_in_production
```

**Important:** Replace `your_actual_gemini_api_key_here` with your real Gemini API key from [Google AI Studio](https://aistudio.google.com/).

### 4. Get Your Gemini API Key
1. Visit [Google AI Studio](https://aistudio.google.com/)
2. Sign in with your Google account
3. Create a new API key
4. Copy the key and paste it in your `.env` file

## Usage

### Starting the Application
```bash
python main.py
```

The application will start on `http://localhost:5000`

### Using the Application

#### Option 1: Resume Upload
1. Click on the "Upload Resume" section
2. Drag & drop your resume or click to browse
3. Supported formats: PDF, DOCX, DOC, TXT (max 16MB)
4. Click "Analyze Resume & Find Jobs"
5. View AI-generated analysis and job recommendations

#### Option 2: Manual Search
1. Fill in the location field (e.g., "New York", "Remote", "London")
2. Select your experience level
3. Enter your skills (comma-separated)
4. Click "Find Job Recommendations"
5. Get personalized search queries and strategies

### Understanding the Results

The application provides:
- **Profile Analysis**: Extracted skills, experience, and location
- **Job Search Queries**: Specific terms to search on LinkedIn
- **Direct LinkedIn Links**: Clickable URLs for immediate job searches
- **Search Strategies**: Tips and strategies for effective job hunting
- **Additional Tips**: Personalized advice based on your profile

## File Structure

```
web_application/
├── main.py                 # Main Flask application
├── .env                    # Environment variables (create this)
├── pyproject.toml         # Project dependencies
├── README.md              # This file
├── templates/             # HTML templates
│   ├── index.html        # Main page with search options
│   └── results.html      # Results display page
└── uploads/              # Temporary file storage (auto-created)
```

## API Endpoints

- `GET /` - Main page with search options
- `POST /upload_resume` - Resume upload and analysis
- `POST /manual_search` - Manual criteria search

## Security Features

- File size limit (16MB)
- Supported file type validation
- Secure file handling with cleanup
- No permanent data storage
- Environment variable protection

## Troubleshooting

### Common Issues

1. **"Module not found" errors**
   - Ensure all dependencies are installed: `pip install -r requirements.txt`

2. **"Gemini API key not found"**
   - Check your `.env` file exists and contains the correct API key
   - Verify the API key is valid and active

3. **File upload errors**
   - Ensure file is under 16MB
   - Check file format (PDF, DOCX, DOC, TXT only)
   - Verify uploads folder has write permissions

4. **AI analysis not working**
   - Check your internet connection
   - Verify Gemini API key is valid
   - Check API usage limits

### Error Messages

- **"No file selected"**: No file was uploaded
- **"Invalid file type"**: Unsupported file format
- **"File too large"**: File exceeds 16MB limit
- **"Could not extract text"**: File parsing failed

## Customization

### Modifying AI Prompts
Edit the prompt strings in `main.py`:
- `analyze_resume_with_gemini()` function for resume analysis
- `generate_job_recommendations_with_gemini()` function for job recommendations

### Styling Changes
Modify the CSS in the HTML templates:
- `templates/index.html` for main page styling
- `templates/results.html` for results page styling

### Adding New File Types
1. Add new extension to `ALLOWED_EXTENSIONS`
2. Create extraction function (e.g., `extract_text_from_new_format()`)
3. Add extraction logic in `upload_resume()` route

## Deployment

### Production Considerations
1. Change `SECRET_KEY` to a strong, random value
2. Set `FLASK_ENV=production`
3. Use a production WSGI server (Gunicorn, uWSGI)
4. Set up proper logging
5. Configure HTTPS
6. Set up environment variables securely

### Docker Deployment
```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["python", "main.py"]
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is open source and available under the MIT License.

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review error messages in the console
3. Verify your Gemini API key is working
4. Check file permissions and formats

## Changelog

### Version 1.0.0
- Initial release with Flask and Gemini AI integration
- Resume upload and analysis
- Manual search criteria
- LinkedIn job recommendation generation
- Modern responsive UI

---

**Note**: This application requires an active Gemini AI API key to function. The free tier includes 15 requests per minute and 1500 requests per day. For production use, consider upgrading to a paid plan.
