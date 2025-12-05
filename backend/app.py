from flask import Flask, request, jsonify
from flask_cors import CORS
from transformers import pipeline
import pdfplumber
import os
import torch
import pytesseract
from PIL import Image
import re

# Initialize the Flask application
app = Flask(__name__)
# Enable Cross-Origin Resource Sharing (CORS) for the app
CORS(app)

# Determine the device to use for model inference (0 for GPU, -1 for CPU)
device = 0 if torch.cuda.is_available() else -1

# Load the Named Entity Recognition (NER) pipeline from Hugging Face Transformers
# Specify the model and the device to use
ner_pipeline = pipeline("ner", model="dslim/bert-base-NER", device=device, aggregation_strategy="simple")

def save_uploaded_file(uploaded_file):
    """
    Save the uploaded file temporarily and return the file path.

    Parameters:
    uploaded_file (FileStorage): The uploaded file from the request.

    Returns:
    str: The path to the saved temporary file.
    """
    # Define the temporary file path
    temp_file_path = os.path.join("temp", uploaded_file.filename)
    # Create the 'temp' directory if it doesn't exist
    os.makedirs("temp", exist_ok=True)
    # Save the uploaded file to the temporary path
    uploaded_file.save(temp_file_path)
    return temp_file_path

def extract_text_from_file(file_path, file_extension):
    """
    Extract text from the uploaded file based on its extension.

    Parameters:
    file_path (str): The path to the file.
    file_extension (str): The file extension (e.g., '.pdf', '.jpg').

    Returns:
    str: The extracted text from the file.
    """
    # Handle image files
    if file_extension.lower() in ['jpg', 'jpeg', 'png']:
        image = Image.open(file_path)
        text = pytesseract.image_to_string(image)
        if not text.strip():
            raise ValueError("No text could be extracted from the image file.")
        return text
    
    # Handle PDF files
    elif file_extension.lower() == 'pdf':
        text = ""
        with pdfplumber.open(file_path) as pdf:
            for page_number, page in enumerate(pdf.pages):
                # Try to extract text
                page_text = page.extract_text()
                if page_text:
                    text += page_text
                else:
                    # If no text is extracted, use OCR
                    page_image = page.to_image()
                    ocr_text = pytesseract.image_to_string(page_image.original)
                    text += ocr_text
        
        if not text.strip():
            raise ValueError("No text could be extracted from the PDF file.")
        return text
    else:
        # Handle text files
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read()
        except UnicodeDecodeError:
            with open(file_path, 'r', encoding='latin-1') as file:
                return file.read()

def extract_email(text):
    """Extract email addresses from text."""
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    emails = re.findall(email_pattern, text)
    return emails[0] if emails else None

def extract_phone(text):
    """Extract phone numbers from text."""
    # Support various phone formats
    phone_patterns = [
        r'\+?\d{1,3}[-.\s]?\(?\d{1,4}\)?[-.\s]?\d{1,4}[-.\s]?\d{1,9}',
        r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}',
        r'\d{10,}',
    ]
    
    for pattern in phone_patterns:
        phones = re.findall(pattern, text)
        if phones:
            # Return the first found phone number, cleaned up
            return phones[0].strip()
    return None

def extract_name(text, entities):
    """Extract name from text using NER entities."""
    # Get the first PERSON entity as name
    for entity in entities:
        if entity['entity_group'] == 'PER':
            return entity['word'].strip()
    
    # Fallback: try to get the first line as name
    first_line = text.split('\n')[0].strip()
    if len(first_line) < 50 and not any(char.isdigit() for char in first_line):
        return first_line
    
    return None

def extract_section_content(text, section_keywords):
    """
    Extract content from a specific section based on keywords.
    
    Parameters:
    text (str): The full CV text
    section_keywords (list): List of possible section header keywords
    
    Returns:
    str: The extracted section content
    """
    lines = text.split('\n')
    section_content = []
    in_section = False
    
    # Common section headers that indicate a new section
    other_sections = ['education', 'experience', 'work', 'skill', 'certificate', 
                     'certification', 'project', 'award', 'achievement', 'summary',
                     'objective', 'about', 'profile', 'reference', 'language']
    
    for i, line in enumerate(lines):
        line_lower = line.lower().strip()
        
        # Check if this line is a section header we're looking for
        if any(keyword.lower() in line_lower for keyword in section_keywords):
            in_section = True
            continue
        
        # Check if we've hit a new section
        if in_section:
            # If the line looks like a section header (short, possibly bold/caps)
            is_header = (len(line.strip()) < 50 and 
                        line.strip() and 
                        any(section in line_lower for section in other_sections) and
                        not any(keyword.lower() in line_lower for keyword in section_keywords))
            
            if is_header:
                break
            
            # Add content to section
            if line.strip():
                section_content.append(line.strip())
    
    return '\n'.join(section_content) if section_content else None

def parse_cv_structure(text):
    """
    Parse CV text and extract structured information.
    
    Parameters:
    text (str): The extracted text from CV
    
    Returns:
    dict: Structured CV information
    """
    # Run NER on the text
    entities = ner_pipeline(text[:512])  # Limit to first 512 chars for name extraction
    
    # Extract structured fields
    cv_data = {
        "name": extract_name(text, entities),
        "email": extract_email(text),
        "phone": extract_phone(text),
        "education": extract_section_content(text, ['Education', 'Academic', 'Degree']),
        "skills": extract_section_content(text, ['Skills', 'Technical Skills', 'Competencies']),
        "certificates": extract_section_content(text, ['Certificate', 'Certification', 'Certifications']),
        "experience": extract_section_content(text, ['Experience', 'Work Experience', 'Employment', 'Work History'])
    }
    
    return cv_data

@app.route('/analyze', methods=['GET', 'POST'])
def analyze_resume():
    """
    Analyze the uploaded resume file to extract structured information.

    Returns:
    Response: A JSON response containing structured CV data or an error message.
    """
    if request.method == 'GET':
        return jsonify({"message": "Send a POST request with a CV file to parse structured information."}), 200

    temp_file_path = None
    try:
        # Check if a file is uploaded in the request
        if 'file' not in request.files:
            return jsonify({"error": "No file uploaded"}), 400

        uploaded_file = request.files['file']
        if not uploaded_file:
            return jsonify({"error": "Empty file"}), 400

        # Get file extension
        file_extension = uploaded_file.filename.split('.')[-1]
        
        # Validate file type
        allowed_extensions = ['pdf', 'txt', 'jpg', 'jpeg', 'png']
        if file_extension.lower() not in allowed_extensions:
            return jsonify({"error": f"Invalid file type. Allowed types: {', '.join(allowed_extensions)}"}), 400

        # Save the uploaded file temporarily
        temp_file_path = save_uploaded_file(uploaded_file)

        # Extract text from the file based on its extension
        extracted_text = extract_text_from_file(temp_file_path, file_extension)

        if not extracted_text.strip():
            return jsonify({"error": "No text extracted from the file"}), 400

        # Parse the CV structure
        cv_data = parse_cv_structure(extracted_text)

        # Return the structured CV data as a JSON response
        return jsonify(cv_data), 200

    except Exception as error:
        # Return an error response
        return jsonify({"error": str(error)}), 500

    finally:
        # Clean up the temporary file after processing
        if temp_file_path and os.path.exists(temp_file_path):
            os.remove(temp_file_path)

@app.route('/', methods=['GET'])
def index():
    """
    Root route to verify the API is running.
    """
    return jsonify({"message": "CV Parsing API is running"})

if __name__ == '__main__':
    # Run the Flask application in debug mode
    app.run(debug=True)
