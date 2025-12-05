
# CV Parsing System

This project is an AI-powered CV Parsing System that extracts structured information from resumes and CVs. It uses OCR technology, Named Entity Recognition (NER), and regex patterns to identify and extract key information such as name, contact details, education, skills, certificates, and work experience.

---

## Features

- **Structured Information Extraction**: Extracts name, email, phone, education, skills, certificates, and experience
- **Multiple File Formats**: Supports PDF, TXT, and image files (JPG, PNG)
- **OCR Support**: Reads text from CV images using Tesseract OCR
- **Modern UI**: Clean Streamlit interface with organized sections
- **AI-Powered**: Uses Hugging Face's NER model for entity recognition

---

## Tech Stack

### **Backend**
- Python with Flask for serving the API
- Hugging Face Transformers for Named Entity Recognition
- Tesseract OCR for text extraction from images
- PDFPlumber for PDF text extraction

### **Frontend**
- Streamlit for web interface

### **AI Model**
- Hugging Face's `dslim/bert-base-NER` for entity extraction

---

## Installation and Setup

### Prerequisites

**Install Tesseract OCR** (Required for image processing)

#### Windows:
1. Download the Tesseract installer from: https://github.com/UB-Mannheim/tesseract/wiki
2. Run the installer (e.g., `tesseract-ocr-w64-setup-5.3.3.20231005.exe`)
3. During installation, note the installation path (default: `C:\Program Files\Tesseract-OCR`)
4. Add Tesseract to your system PATH:
   - Press `Win + R`, type `sysdm.cpl`, press Enter
   - Go to "Advanced" tab → "Environment Variables"
   - Under "System variables", find and select "Path", click "Edit"
   - Click "New" and add: `C:\Program Files\Tesseract-OCR`
   - Click "OK" on all dialogs
5. Restart your terminal/command prompt

**Verify installation:**
```bash
tesseract --version
```

#### Linux:
```bash
sudo apt-get update
sudo apt-get install tesseract-ocr
```

#### macOS:
```bash
brew install tesseract
```

---

### Clone the Repository
```bash
git clone https://github.com/allanninal/ai-resume-analyzer.git
cd ai-resume-analyzer
```

### Backend Setup
1. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   venv\Scripts\activate     # Windows
   ```

2. Install the dependencies:
   ```bash
   pip install -r backend/requirements.txt
   ```

3. Run the Flask backend:
   ```bash
   python backend/app.py
   ```
   The backend will run on `http://127.0.0.1:5000`

### Frontend Setup
1. Install Streamlit (if not already installed):
   ```bash
   pip install streamlit
   ```

2. Run the Streamlit app:
   ```bash
   streamlit run streamlit_app.py
   ```
   The app will open in your browser at `http://localhost:8501`

---

## Usage

1. **Start both servers** (backend and frontend)
2. **Upload CV**: Upload a resume in PDF, TXT, or image format (JPG, PNG)
3. **Parse CV**: Click the "Parse CV" button
4. **View Results**: See extracted information organized by sections:
   - Personal Information (Name, Email, Phone)
   - Education
   - Skills
   - Certificates
   - Work Experience

---

## How It Works

1. **File Upload**: User uploads a CV file (PDF, TXT, or image)
2. **Text Extraction**: 
   - Images: Tesseract OCR extracts text
   - PDFs: PDFPlumber extracts text (with OCR fallback)
   - TXT: Direct text reading
3. **Field Extraction**:
   - Email & Phone: Regex pattern matching
   - Name: NER model identifies PERSON entities
   - Sections: Pattern matching for section headers (Education, Skills, etc.)
4. **Structured Output**: Returns JSON with all extracted fields
5. **Display**: Streamlit UI shows data in organized sections

---

## Troubleshooting

### Tesseract Not Found Error
If you see `tesseract is not installed or it's not in your PATH`:
1. Verify Tesseract is installed: `tesseract --version`
2. If not installed, follow the Prerequisites section above
3. Make sure Tesseract is in your system PATH
4. Restart your terminal/IDE after adding to PATH

### Alternative: Specify Tesseract Path in Code
If you can't add to PATH, edit `backend/app.py` and add this line after imports:
```python
import pytesseract
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
```

---

## What's Next?

1. **Improved Extraction**: Fine-tune models for better accuracy
2. **More Fields**: Add support for languages, hobbies, references
3. **Job Matching**: Compare CV against job descriptions
4. **Export Options**: Export parsed data to JSON, PDF, or Excel
5. **Multi-Language Support**: Support CVs in different languages

---

## License

This project is licensed under the MIT License. See the `LICENSE` file for details.

---

## Support

If you find this project helpful, consider supporting me on Ko-fi:  
[ko-fi.com/allanninal](https://ko-fi.com/allanninal)
