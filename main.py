import os
import PyPDF2
import docx
import requests
from flask import Flask, render_template, request, jsonify, flash, redirect, url_for
from werkzeug.utils import secure_filename
import google.generativeai as genai
from dotenv import load_dotenv
import json
import re

# Load environment variables
load_dotenv()

app = Flask(__name__)
#app.secret_key = os.getenv('SECRET_KEY', 'dev-secret-key')

# Configure Gemini AI
genai.configure(api_key='AIzaSyCfICh5pXgYr0LM12UHOyWVkuVH9RQ1s9A')

def check_available_models():
    """Check and display available Gemini models"""
    try:
        models = genai.list_models()
        print("Available models:")
        for model in models:
            if 'gemini' in model.name.lower():
                print(f"  - {model.name}")
        return True
    except Exception as e:
        print(f"Error checking models: {e}")
        return False

# Check available models on startup
#check_available_models()

# Configure upload folder
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'pdf', 'docx', 'doc', 'txt'}

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def extract_text_from_pdf(file_path):
    """Extract text from PDF file"""
    try:
        with open(file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text()
        return text
    except Exception as e:
        print(f"Error reading PDF: {e}")
        return ""

def extract_text_from_docx(file_path):
    """Extract text from DOCX file"""
    try:
        doc = docx.Document(file_path)
        text = ""
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
        return text
    except Exception as e:
        print(f"Error reading DOCX: {e}")
        return ""

def extract_text_from_txt(file_path):
    """Extract text from TXT file"""
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            return file.read()
    except Exception as e:
        print(f"Error reading TXT: {e}")
        return ""

def analyze_resume_with_gemini(resume_text):
    """Analyze resume using Gemini AI to extract skills and experience"""
    try:
        # Use gemini-1.5-flash model (most reliable and cost-effective)
        try:
            model = genai.GenerativeModel('gemini-1.5-flash')
            print("Using gemini-1.5-flash model")
        except Exception as e:
            raise Exception(f"Failed to initialize gemini-1.5-flash model: {e}")
        
        prompt = f"""
        Analyze the following resume and extract key information for job matching:
        
        Resume Text:
        {resume_text[:2000]}  # Limit text length for better processing
        
        Please provide a JSON response with the following EXACT structure:
        {{
            "skills": ["skill1", "skill2", "skill3", "skill4", "skill5"],
            "experience_years": "X years",
            "location": "preferred_location",
            "summary": "brief_summary_of_candidate",
            "job_titles": ["title1", "title2", "title3"],
            "industry": "primary_industry"
        }}
        
        Instructions:
        1. Extract 5-8 most relevant technical skills and programming languages
        2. Determine years of experience from work history
        3. Identify preferred location if mentioned
        4. Provide 2-3 relevant job titles based on experience
        5. Identify the primary industry (e.g., "Software Development", "Data Science", "Marketing")
        6. Ensure the response is valid JSON
        """
        
        response = model.generate_content(prompt)
        
        try:
            # Look for JSON in the response
            json_match = re.search(r'\{.*\}', response.text, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
                # Validate required fields
                required_fields = ['skills', 'experience_years', 'location', 'summary']
                if all(field in result for field in required_fields):
                    return result
                else:
                    raise ValueError("Missing required fields")
            else:
                raise ValueError("No JSON found in response")
        except (json.JSONDecodeError, ValueError) as e:
            print(f"JSON parsing error: {e}")
            return generate_fallback_resume_analysis(resume_text)
            
    except Exception as e:
        print(f"Error with Gemini AI: {e}")
        return generate_fallback_resume_analysis(resume_text)

def generate_fallback_resume_analysis(resume_text):
    """Generate intelligent fallback analysis when Gemini AI fails"""
    # Simple keyword extraction for fallback
    text_lower = resume_text.lower()
    
    # Common skills detection
    skills = []
    skill_keywords = {
        'programming': ['python', 'java', 'javascript', 'c++', 'c#', 'php', 'ruby', 'go', 'rust', 'swift'],
        'web_dev': ['html', 'css', 'react', 'angular', 'vue', 'node.js', 'django', 'flask', 'spring'],
        'data': ['sql', 'mongodb', 'postgresql', 'mysql', 'redis', 'elasticsearch', 'hadoop', 'spark'],
        'cloud': ['aws', 'azure', 'gcp', 'docker', 'kubernetes', 'terraform', 'jenkins'],
        'ai_ml': ['machine learning', 'deep learning', 'tensorflow', 'pytorch', 'scikit-learn', 'nlp']
    }
    
    for category, skill_list in skill_keywords.items():
        for skill in skill_list:
            if skill in text_lower:
                skills.append(skill.title())
    
    # Experience detection
    experience_patterns = [
        r'(\d+)\+?\s*years?\s*of?\s*experience',
        r'experience:\s*(\d+)\+?\s*years?',
        r'(\d+)\+?\s*years?\s*in\s*the\s*field'
    ]
    
    experience_years = "3-5 years"  # Default
    for pattern in experience_patterns:
        match = re.search(pattern, text_lower)
        if match:
            years = int(match.group(1))
            if years <= 2:
                experience_years = "Entry Level (0-2 years)"
            elif years <= 5:
                experience_years = "Mid Level (3-5 years)"
            elif years <= 10:
                experience_years = "Senior Level (6-10 years)"
            else:
                experience_years = "Executive (10+ years)"
            break
    
    # Location detection
    location = "Remote"
    location_patterns = [
        r'location:\s*([^\n]+)',
        r'based\s+in\s+([^\n]+)',
        r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*),\s*[A-Z]{2}'
    ]
    
    for pattern in location_patterns:
        match = re.search(pattern, text_lower)
        if match:
            location = match.group(1).strip().title()
            break
    
    return {
        "skills": skills[:8] if skills else ["Python", "Web Development", "Problem Solving"],
        "experience_years": experience_years,
        "location": location,
        "summary": "Experienced professional with strong technical skills",
        "job_titles": ["Software Developer", "Technical Specialist", "IT Professional"],
        "industry": "Software Development"
    }

def generate_job_recommendations_with_gemini(skills, experience, location):
    """Generate job recommendations using Gemini AI"""
    try:
        # Use gemini-1.5-flash model (most reliable and cost-effective)
        try:
            model = genai.GenerativeModel('gemini-1.5-flash')
            print("Using gemini-1.5-flash model")
        except Exception as e:
            raise Exception(f"Failed to initialize gemini-1.5-flash model: {e}")
        
        # Convert experience to LinkedIn format
        experience_mapping = {
            "Entry Level (0-2 years)": "1",
            "Mid Level (3-5 years)": "2", 
            "Senior Level (6-10 years)": "3",
            "Executive (10+ years)": "4"
        }
        
        linkedin_experience = experience_mapping.get(experience, "2")
        
        prompt = f"""
        As a career expert, create specific LinkedIn job search recommendations for:
        
        Skills: {', '.join(skills) if isinstance(skills, list) else skills}
        Experience Level: {experience}
        Location: {location}
        
        Provide a JSON response with this EXACT structure:
        {{
            "job_queries": [
                "specific job search query 1",
                "specific job search query 2", 
                "specific job search query 3",
                "specific job search query 4",
                "specific job search query 5"
            ],
            "linkedin_search_urls": [
                "https://www.linkedin.com/jobs/search/?keywords=query1&location={location}&f_E={linkedin_experience}",
                "https://www.linkedin.com/jobs/search/?keywords=query2&location={location}&f_E={linkedin_experience}"
            ],
            "search_strategies": [
                "Specific actionable strategy 1",
                "Specific actionable strategy 2",
                "Specific actionable strategy 3"
            ],
            "additional_tips": "Specific, actionable advice for this profile"
        }}
        
        Guidelines:
        1. Make queries specific and industry-relevant
        2. Include skill combinations and job titles
        3. Provide actionable search strategies
        4. Ensure URLs use proper LinkedIn parameters
        5. Make tips specific to the candidate's profile
        """
        
        response = model.generate_content(prompt)
        
        try:
            json_match = re.search(r'\{.*\}', response.text, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
                # Validate and enhance the result
                if 'job_queries' in result and 'linkedin_search_urls' in result:
                    return result
                else:
                    raise ValueError("Invalid response structure")
            else:
                raise ValueError("No JSON found in response")
        except (json.JSONDecodeError, ValueError) as e:
            print(f"JSON parsing error: {e}")
            return generate_intelligent_fallback_recommendations(skills, experience, location)
            
    except Exception as e:
        print(f"Error with Gemini AI: {e}")
        return generate_intelligent_fallback_recommendations(skills, experience, location)

def generate_intelligent_fallback_recommendations(skills, experience, location):
    """Generate intelligent fallback job recommendations"""
    skills_str = ', '.join(skills) if isinstance(skills, list) else skills
    
    # Experience-based job title mapping
    experience_jobs = {
        "Entry Level (0-2 years)": ["Junior", "Entry Level", "Graduate", "Associate"],
        "Mid Level (3-5 years)": ["", "Mid Level", "Experienced"],
        "Senior Level (6-10 years)": ["Senior", "Lead", "Principal"],
        "Executive (10+ years)": ["Senior", "Lead", "Principal", "Manager", "Director"]
    }
    
    job_prefixes = experience_jobs.get(experience, [""])
    
    # Generate specific job queries
    queries = []
    for prefix in job_prefixes[:3]:
        if skills_str.lower().find('python') != -1 or skills_str.lower().find('javascript') != -1:
            queries.append(f"{prefix} Software Developer {skills_str}")
        elif skills_str.lower().find('data') != -1 or skills_str.lower().find('analytics') != -1:
            queries.append(f"{prefix} Data Analyst {skills_str}")
        elif skills_str.lower().find('machine learning') != -1 or skills_str.lower().find('ai') != -1:
            queries.append(f"{prefix} Machine Learning Engineer {skills_str}")
        else:
            queries.append(f"{prefix} {skills_str} Professional")
    
    # Add more specific queries
    queries.extend([
        f"{skills_str} {experience} experience {location}",
        f"Remote {skills_str} positions",
        f"{skills_str} developer {location}"
    ])
    
    # Generate LinkedIn URLs with proper parameters
    urls = []
    for query in queries[:5]:
        encoded_query = requests.utils.quote(query)
        encoded_location = requests.utils.quote(location)
        
        # Map experience to LinkedIn experience codes
        exp_code = "2"  # Default to mid-level
        if "Entry Level" in experience:
            exp_code = "1"
        elif "Senior" in experience:
            exp_code = "3"
        elif "Executive" in experience:
            exp_code = "4"
        
        url = f"https://www.linkedin.com/jobs/search/?keywords={encoded_query}&location={encoded_location}&f_E={exp_code}"
        urls.append(url)
    
    return {
        "job_queries": queries[:5],
        "linkedin_search_urls": urls,
        "search_strategies": [
            f"Search for '{skills_str}' positions with {experience} level experience",
            f"Use location filters for {location} and set experience level to {experience}",
            f"Combine specific skills like '{skills_str}' with job titles in your search",
            f"Set up job alerts for '{skills_str}' positions in {location}",
            f"Network with professionals in {location} who work with {skills_str}"
        ],
        "additional_tips": f"Focus on {location} opportunities and tailor your applications to highlight your {skills_str} experience. Consider remote positions if {location} has limited opportunities."
    }

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/test_gemini')
def test_gemini():
    """Test route to check Gemini AI connection and available models"""
    try:
        # Check API key
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            return jsonify({
                'error': 'GEMINI_API_KEY not found in environment variables',
                'status': 'failed'
            })
        
        # List available models
        models = genai.list_models()
        gemini_models = [model.name for model in models if 'gemini' in model.name.lower()]
        
        # Test gemini-1.5-flash model
        try:
            test_model = genai.GenerativeModel('gemini-1.5-flash')
            response = test_model.generate_content("Say hello")
            working_model = 'gemini-1.5-flash'
        except Exception as e:
            working_model = None
        
        return jsonify({
            'status': 'success',
            'api_key_found': bool(api_key),
            'api_key_length': len(api_key) if api_key else 0,
            'available_models': gemini_models,
            'working_model': working_model,
            'test_response': response.text if working_model else None
        })
        
    except Exception as e:
        return jsonify({
            'error': str(e),
            'status': 'failed'
        })

@app.route('/upload_resume', methods=['POST'])
def upload_resume():
    if 'resume' not in request.files:
        flash('No file selected', 'error')
        return redirect(url_for('index'))
    
    file = request.files['resume']
    if file.filename == '':
        flash('No file selected', 'error')
        return redirect(url_for('index'))
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        
        try:
            # Extract text based on file type
            if filename.endswith('.pdf'):
                resume_text = extract_text_from_pdf(file_path)
            elif filename.endswith('.docx'):
                resume_text = extract_text_from_docx(file_path)
            elif filename.endswith('.txt'):
                resume_text = extract_text_from_txt(file_path)
            else:
                resume_text = ""
            
            if not resume_text.strip():
                flash('Could not extract text from the uploaded file', 'error')
                return redirect(url_for('index'))
            
            # Analyze resume with Gemini AI
            analysis = analyze_resume_with_gemini(resume_text)
            
            # Generate job recommendations
            recommendations = generate_job_recommendations_with_gemini(
                analysis['skills'],
                analysis['experience_years'],
                analysis['location']
            )
            
            # Clean up uploaded file
            os.remove(file_path)
            
            return render_template('results.html', 
                                analysis=analysis, 
                                recommendations=recommendations,
                                source="resume")
            
        except Exception as e:
            flash(f'Error processing file: {str(e)}', 'error')
            return redirect(url_for('index'))
    
    flash('Invalid file type. Please upload PDF, DOCX, or TXT files only.', 'error')
    return redirect(url_for('index'))

@app.route('/manual_search', methods=['POST'])
def manual_search():
    location = request.form.get('location', '')
    experience = request.form.get('experience', '')
    skills = request.form.get('skills', '').split(',')
    skills = [skill.strip() for skill in skills if skill.strip()]
    
    if not location or not experience or not skills:
        flash('Please fill in all fields', 'error')
        return redirect(url_for('index'))
    
    # Generate job recommendations
    recommendations = generate_job_recommendations_with_gemini(skills, experience, location)
    
    analysis = {
        "skills": skills,
        "experience_years": experience,
        "location": location,
        "summary": f"Searching for {', '.join(skills)} positions with {experience} experience in {location}",
        "job_titles": [f"{skill} Professional" for skill in skills[:3]],
        "industry": "Technology"
    }
    
    return render_template('results.html', 
                         analysis=analysis, 
                         recommendations=recommendations,
                         source="manual")

@app.errorhandler(413)
def too_large(e):
    flash('File too large. Maximum size is 16MB.', 'error')
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)