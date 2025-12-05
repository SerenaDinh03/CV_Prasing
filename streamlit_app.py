import streamlit as st
import requests
import os

# Set page configuration
st.set_page_config(page_title="CV Parsing System", page_icon="📄", layout="wide")

# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        margin-bottom: 0.5rem;
    }
    .section-header {
        font-size: 1.3rem;
        font-weight: bold;
        color: #2c3e50;
        margin-top: 1rem;
        margin-bottom: 0.5rem;
        border-bottom: 2px solid #3498db;
        padding-bottom: 0.3rem;
    }
    .info-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
        border-left: 4px solid #3498db;
    }
    .field-label {
        font-weight: bold;
        color: #555;
    }
    .field-value {
        color: #333;
        margin-left: 0.5rem;
    }
    </style>
""", unsafe_allow_html=True)

# Title and description
st.markdown('<div class="main-header">📄 CV Parsing System</div>', unsafe_allow_html=True)
st.write("Upload a CV (PDF, TXT, or Image) to extract structured information.")

# Create two columns
col1, col2 = st.columns([1, 2])

with col1:
    # File uploader
    uploaded_file = st.file_uploader("Choose a CV file", type=["pdf", "txt", "jpg", "jpeg", "png"])
    
    if uploaded_file is not None:
        # Display file details
        st.success("✅ File uploaded successfully!")
        st.write(f"**Filename:** {uploaded_file.name}")
        st.write(f"**Size:** {uploaded_file.size} bytes")
        
        # Analyze button
        analyze_button = st.button("🔍 Parse CV", type="primary", use_container_width=True)
    else:
        analyze_button = False

with col2:
    if uploaded_file is not None and analyze_button:
        with st.spinner("Parsing CV..."):
            try:
                # Prepare the file for the request
                files = {"file": (uploaded_file.name, uploaded_file, uploaded_file.type)}
                
                # Send POST request to the backend
                response = requests.post("http://127.0.0.1:5000/analyze", files=files)
                
                if response.status_code == 200:
                    cv_data = response.json()
                    
                    st.success("✅ CV Parsed Successfully!")
                    
                    # Personal Information Section
                    st.markdown('<div class="section-header">👤 Personal Information</div>', unsafe_allow_html=True)
                    
                    personal_info = []
                    if cv_data.get("name"):
                        personal_info.append(f"**Name:** {cv_data['name']}")
                    if cv_data.get("email"):
                        personal_info.append(f"**Email:** {cv_data['email']}")
                    if cv_data.get("phone"):
                        personal_info.append(f"**Phone:** {cv_data['phone']}")
                    
                    if personal_info:
                        st.markdown('<div class="info-card">' + '<br>'.join(personal_info) + '</div>', unsafe_allow_html=True)
                    else:
                        st.info("No personal information found")
                    
                    # Education Section
                    st.markdown('<div class="section-header">🎓 Education</div>', unsafe_allow_html=True)
                    if cv_data.get("education"):
                        st.markdown(f'<div class="info-card">{cv_data["education"].replace(chr(10), "<br>")}</div>', unsafe_allow_html=True)
                    else:
                        st.info("No education information found")
                    
                    # Skills Section
                    st.markdown('<div class="section-header">💼 Skills</div>', unsafe_allow_html=True)
                    if cv_data.get("skills"):
                        st.markdown(f'<div class="info-card">{cv_data["skills"].replace(chr(10), "<br>")}</div>', unsafe_allow_html=True)
                    else:
                        st.info("No skills information found")
                    
                    # Certificates Section
                    st.markdown('<div class="section-header">🏆 Certificates</div>', unsafe_allow_html=True)
                    if cv_data.get("certificates"):
                        st.markdown(f'<div class="info-card">{cv_data["certificates"].replace(chr(10), "<br>")}</div>', unsafe_allow_html=True)
                    else:
                        st.info("No certificates information found")
                    
                    # Experience Section
                    st.markdown('<div class="section-header">💼 Experience</div>', unsafe_allow_html=True)
                    if cv_data.get("experience"):
                        st.markdown(f'<div class="info-card">{cv_data["experience"].replace(chr(10), "<br>")}</div>', unsafe_allow_html=True)
                    else:
                        st.info("No experience information found")
                    
                    # Show raw JSON data in an expander
                    with st.expander("📋 View Raw JSON Data"):
                        st.json(cv_data)
                        
                else:
                    st.error(f"❌ Error: {response.status_code}")
                    try:
                        error_data = response.json()
                        st.error(error_data.get("error", "Unknown error"))
                    except:
                        st.error("Could not parse error response.")
                        
            except requests.exceptions.ConnectionError:
                st.error("❌ Could not connect to the backend server. Make sure it's running on http://127.0.0.1:5000")
                st.info("Start the backend with: `python backend/app.py`")
            except Exception as e:
                st.error(f"❌ An unexpected error occurred: {e}")
    
    elif uploaded_file is None:
        # Show instructions when no file is uploaded
        st.info("👈 Upload a CV file to get started")
        st.markdown("""
        ### Supported Formats
        - 📄 PDF files
        - 📝 Text files (.txt)
        - 🖼️ Images (.jpg, .jpeg, .png)
        
        ### Extracted Information
        - Name
        - Email
        - Phone Number
        - Education
        - Skills
        - Certificates
        - Work Experience
        """)

# Footer
st.markdown("---")
st.markdown("**CV Parsing System** | Powered by Flask, Transformers & Streamlit")
