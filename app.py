import os
import streamlit as st
import requests
import pandas as pd
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configuration
BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")

# Set page config
st.set_page_config(
    page_title="AI Legal Assistant",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize Session States
if "theme" not in st.session_state:
    st.session_state.theme = "dark"
if "last_analysis" not in st.session_state:
    st.session_state.last_analysis = None
if "last_case_id" not in st.session_state:
    st.session_state.last_case_id = None
if "last_query" not in st.session_state:
    st.session_state.last_query = None

# Custom CSS styling for Light / Dark themes with high-quality typography
def inject_custom_css():
    theme = st.session_state.theme
    
    # Common styles & fonts
    common_css = """
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&family=Playfair+Display:ital,wght@0,400;0,600;0,700;1,400&display=swap" rel="stylesheet">
    <style>
    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif;
    }
    .main-title {
        font-family: 'Playfair Display', serif;
        font-weight: 700;
        font-size: 2.8rem;
        margin-bottom: 0.2rem;
    }
    .subtitle {
        font-size: 1.1rem;
        margin-bottom: 1.8rem;
        font-weight: 300;
    }
    .section-card {
        padding: 1.5rem;
        border-radius: 12px;
        margin-bottom: 1.2rem;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.05);
        border: 1px solid;
    }
    .section-card h4 {
        margin-top: 0;
        margin-bottom: 0.6rem;
        font-family: 'Playfair Display', serif;
        font-weight: 600;
        font-size: 1.35rem;
        display: flex;
        align-items: center;
        gap: 8px;
    }
    .disclaimer-box {
        padding: 1.2rem;
        border-radius: 8px;
        border-left: 4px solid #d97706;
        margin-top: 1.5rem;
    }
    .disclaimer-box p {
        margin: 0;
        font-size: 0.95rem;
        font-weight: 500;
    }
    .glow-header {
        background: linear-gradient(135deg, #1e3a8a, #0f172a);
        padding: 2.5rem;
        border-radius: 16px;
        color: white;
        margin-bottom: 2rem;
        position: relative;
        overflow: hidden;
        border: 1px solid rgba(255, 255, 255, 0.1);
    }
    .glow-header::after {
        content: "";
        position: absolute;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: radial-gradient(circle, rgba(147,197,253,0.1) 0%, rgba(255,255,255,0) 70%);
        pointer-events: none;
    }
    .badge {
        display: inline-block;
        padding: 0.25rem 0.6rem;
        font-size: 0.75rem;
        font-weight: 600;
        border-radius: 9999px;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    </style>
    """
    
    if theme == "dark":
        theme_css = """
        <style>
        .glow-header {
            background: linear-gradient(135deg, #1A365D, #1A202C);
        }
        .main-title {
            color: #E2E8F0;
        }
        .subtitle {
            color: #A0AEC0;
        }
        .section-card {
            background-color: #1A202C;
            border-color: #2D3748;
            color: #E2E8F0;
        }
        .section-card h4 {
            color: #63B3ED;
        }
        .disclaimer-box {
            background-color: #2A1C0A;
            border-color: #D69E2E;
            color: #F6AD55;
        }
        .stTextArea textarea, .stTextInput input {
            background-color: #2D3748 !important;
            color: #E2E8F0 !important;
            border: 1px solid #4A5568 !important;
        }
        .stSelectbox select {
            background-color: #2D3748 !important;
            color: #E2E8F0 !important;
        }
        .badge {
            background-color: #2D3748;
            color: #63B3ED;
            border: 1px solid #4A5568;
        }
        </style>
        """
    else:
        theme_css = """
        <style>
        .glow-header {
            background: linear-gradient(135deg, #2B6CB0, #EDF2F7);
            color: #1A365D;
            border: 1px solid #CBD5E0;
        }
        .glow-header h1, .glow-header p {
            color: #1A365D !important;
        }
        .main-title {
            color: #1A365D;
        }
        .subtitle {
            color: #4A5568;
        }
        .section-card {
            background-color: #FFFFFF;
            border-color: #E2E8F0;
            color: #2D3748;
        }
        .section-card h4 {
            color: #2B6CB0;
        }
        .disclaimer-box {
            background-color: #FEFCBF;
            border-color: #D69E2E;
            color: #744210;
        }
        .badge {
            background-color: #E2E8F0;
            color: #2B6CB0;
            border: 1px solid #CBD5E0;
        }
        </style>
        """
    
    st.markdown(common_css + theme_css, unsafe_allow_html=True)

# Inject the selected CSS theme
inject_custom_css()

# API Interaction Helpers
def check_api_health():
    try:
        response = requests.get(f"{BACKEND_URL}/api/health", timeout=3)
        return response.status_code == 200
    except:
        return False

def analyze_legal_query(query: str, doc_context: str = "", filename: str = None):
    try:
        payload = {
            "query": query,
            "doc_context": doc_context,
            "source_pdf": filename
        }
        response = requests.post(f"{BACKEND_URL}/api/analyze", json=payload, timeout=45)
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"Backend API Error: {response.text}")
            return None
    except Exception as e:
        st.error(f"Failed to communicate with backend: {e}")
        return None

def summarize_legal_doc(text: str, filename: str):
    try:
        payload = {
            "doc_text": text,
            "file_name": filename
        }
        response = requests.post(f"{BACKEND_URL}/api/summarize", json=payload, timeout=45)
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"Backend API Error: {response.text}")
            return None
    except Exception as e:
        st.error(f"Failed to communicate with backend: {e}")
        return None

def extract_pdf_text_via_api(file_bytes, filename):
    try:
        files = {"file": (filename, file_bytes, "application/pdf")}
        response = requests.post(f"{BACKEND_URL}/api/extract-pdf", files=files, timeout=30)
        if response.status_code == 200:
            return response.json().get("text", "")
        else:
            st.error(f"Failed to extract PDF text: {response.text}")
            return ""
    except Exception as e:
        st.error(f"Error calling PDF extraction API: {e}")
        return ""

# Sidebar Menu and Controls
with st.sidebar:
    st.markdown(
        """
        <div style='text-align: center; margin-bottom: 1rem;'>
            <span style='font-size: 3.5rem;'>⚖️</span>
            <h2 style='font-family: "Playfair Display", serif; margin-top: 0.2rem; margin-bottom: 0.5rem;'>Nyaya Mitra</h2>
            <p style='font-size: 0.85rem; color: #718096; margin-top: 0;'>AI Legal Assistant & Document Summarizer</p>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    st.markdown("---")
    
    # Navigation
    menu = st.radio(
        "Navigation Menu",
        ["⚖️ Legal Chat Assistant", "📄 Document Summarizer", "📊 Admin Case Records"],
        index=0
    )
    
    st.markdown("---")
    
    # Theme control
    st.subheader("Appearance Theme")
    theme_col1, theme_col2 = st.columns(2)
    with theme_col1:
        if st.button("☀️ Light Mode", use_container_width=True):
            st.session_state.theme = "light"
            st.rerun()
    with theme_col2:
        if st.button("🌙 Dark Mode", use_container_width=True):
            st.session_state.theme = "dark"
            st.rerun()
            
    st.markdown("---")
    
    # API Health indicator
    is_healthy = check_api_health()
    if is_healthy:
        st.markdown("<p style='color: #48BB78; font-weight: bold;'>🟢 Backend API Connected</p>", unsafe_allow_html=True)
    else:
        st.markdown("<p style='color: #F56565; font-weight: bold;'>🔴 Backend API Disconnected</p>", unsafe_allow_html=True)
        st.info("Ensure the FastAPI backend is running via:\nuvicorn main:app --reload --port 8000")
        
    st.markdown("---")
    st.markdown(
        """
        <div style='font-size: 0.8rem; color: #718096; text-align: justify;'>
            <b>Disclaimer:</b> Nyaya Mitra is an educational AI research tool. It does not provide legal representation or legal advice. Use this tool only to understand general Indian laws.
        </div>
        """,
        unsafe_allow_html=True
    )

# Header Section
st.markdown(
    """
    <div class='glow-header'>
        <h1 class='main-title' style='margin:0; color: white;'>Nyaya Mitra (न्याय मित्र)</h1>
        <p class='subtitle' style='margin:0; margin-top:0.4rem; color: #E2E8F0;'>An intelligent legal reasoning engine designed to interpret Indian civil, criminal, and constitutional laws.</p>
    </div>
    """,
    unsafe_allow_html=True
)

# Render Markdown sections as casual text format directly on the home page
def render_styled_cards(markdown_text):
    if not markdown_text:
        return
        
    # Clean code blocks wrappers (e.g. ```markdown) if returned by the AI
    cleaned_text = markdown_text.strip()
    if cleaned_text.startswith("```markdown"):
        cleaned_text = cleaned_text[11:]
    elif cleaned_text.startswith("```"):
        cleaned_text = cleaned_text[3:]
    if cleaned_text.endswith("```"):
        cleaned_text = cleaned_text[:-3]
    cleaned_text = cleaned_text.strip()

    # Split disclaimer from the main content so we can highlight it safely
    disclaimer_marker = "### Important Disclaimer"
    if disclaimer_marker in cleaned_text:
        parts = cleaned_text.split(disclaimer_marker)
        main_content = parts[0].strip()
        disclaimer_content = parts[1].strip()
        
        # Render main content as casual text format
        st.markdown(main_content)
        
        # Render disclaimer in a clean, prominent warning box
        st.warning(f"⚠️ **Important Disclaimer**\n\n{disclaimer_content.replace('**', '')}")
    else:
        # Fallback if marker is different
        st.markdown(cleaned_text)


# --- ROUTE 1: LEGAL CHAT ASSISTANT ---
if menu == "⚖️ Legal Chat Assistant":
    st.subheader("⚖️ Natural Language Case Consultation")
    st.write("Enter your legal query below. Focus on Indian statutes like BNS, BNSS, BSA, Cyber crime, Property, or Family Law.")
    
    # Input Area
    query_input = st.text_area(
        "Describe the facts of your situation in detail:",
        height=180,
        placeholder="Example: I rented a commercial shop in Delhi, and the landlord is forcing me to vacate within 7 days without prior notice as agreed in our rental contract. What are my legal rights under Indian property laws?"
    )
    
    # Optional PDF upload for context
    st.write("---")
    pdf_col1, pdf_col2 = st.columns([2, 1])
    
    uploaded_pdf = None
    extracted_context = ""
    
    with pdf_col1:
        uploaded_pdf = st.file_uploader(
            "Upload an associated case document (PDF) to attach as background context (optional)",
            type=["pdf"]
        )
    
    with pdf_col2:
        if uploaded_pdf is not None:
            st.success(f"File uploaded: {uploaded_pdf.name}")
            with st.spinner("Extracting text from PDF..."):
                pdf_bytes = uploaded_pdf.read()
                extracted_context = extract_pdf_text_via_api(pdf_bytes, uploaded_pdf.name)
                if extracted_context:
                    st.info(f"Successfully extracted {len(extracted_context)} characters of text for background context.")
                else:
                    st.warning("Could not extract clean text from the PDF. The file might be scanned or image-based.")
    
    # Submit Button
    submit_btn = st.button("⚖️ Analyze Legal Situation", type="primary", use_container_width=True)
    
    if submit_btn:
        if not query_input.strip():
            st.warning("Please provide details of your legal situation before submitting.")
        else:
            with st.spinner("Analyzing facts, mapping legal principles, and generating guidance..."):
                result = analyze_legal_query(
                    query=query_input,
                    doc_context=extracted_context,
                    filename=uploaded_pdf.name if uploaded_pdf else None
                )
                if result:
                    st.session_state.last_analysis = result["analysis"]
                    st.session_state.last_case_id = result["case_id"]
                    st.session_state.last_query = query_input
                    st.success("Case analyzed successfully and saved to history!")
                    
    # Display Results
    if st.session_state.last_analysis:
        st.markdown("---")
        st.subheader("📋 Analysis Results")
        
        # Download button
        case_id = st.session_state.last_case_id
        pdf_download_url = f"{BACKEND_URL}/api/cases/{case_id}/download-pdf"
        
        try:
            pdf_response = requests.get(pdf_download_url, timeout=5)
            if pdf_response.status_code == 200:
                st.download_button(
                    label="📥 Download Detailed Analysis PDF",
                    data=pdf_response.content,
                    file_name=f"NyayaMitra_Legal_Analysis_{case_id}.pdf",
                    mime="application/pdf"
                )
            else:
                st.warning("Download PDF generation is pending backend initialization.")
        except:
            st.warning("Could not establish download path to backend server.")
            
        render_styled_cards(st.session_state.last_analysis)


# --- ROUTE 2: DOCUMENT SUMMARIZER ---
elif menu == "📄 Document Summarizer":
    st.subheader("📄 Legal Document Text Summarizer")
    st.write("Upload legal documents (contracts, court judgments, legal notices) to generate concise, structured summaries focused on key liabilities, timelines, and legal implications.")
    
    doc_file = st.file_uploader(
        "Upload legal PDF document to summarize:",
        type=["pdf"],
        key="summarizer_uploader"
    )
    
    summarize_btn = st.button("📄 Summarize Document", type="primary", use_container_width=True)
    
    if doc_file and summarize_btn:
        with st.spinner("Extracting text and analyzing document structure..."):
            file_bytes = doc_file.read()
            doc_text = extract_pdf_text_via_api(file_bytes, doc_file.name)
            
            if not doc_text.strip():
                st.error("The document contains no readable text. Ensure it is not scanned/image-only.")
            else:
                st.info(f"Extracted {len(doc_text)} characters. Starting summary model...")
                summary_result = summarize_legal_doc(doc_text, doc_file.name)
                
                if summary_result:
                    st.success("Document analyzed and summary generated!")
                    st.subheader(f"Summary for: {doc_file.name}")
                    
                    # Highlight details
                    st.markdown(
                        f"""
                        <div class='section-card'>
                            <h4 style='color: #4299E1;'>📝 Document Details</h4>
                            <p><b>Filename:</b> {doc_file.name}</p>
                            <p><b>Character Length:</b> {len(doc_text)} chars</p>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                    
                    st.markdown("### ✨ AI Generated Summary")
                    
                    # Clean code blocks wrappers
                    cleaned_summary = summary_result["summary"].strip()
                    if cleaned_summary.startswith("```markdown"):
                        cleaned_summary = cleaned_summary[11:]
                    elif cleaned_summary.startswith("```"):
                        cleaned_summary = cleaned_summary[3:]
                    if cleaned_summary.endswith("```"):
                        cleaned_summary = cleaned_summary[:-3]
                    cleaned_summary = cleaned_summary.strip()
                    
                    st.markdown(cleaned_summary)
                    
                    # PDF Download for Summary
                    pdf_download_url = f"{BACKEND_URL}/api/cases/{summary_result['case_id']}/download-pdf"
                    try:
                        pdf_response = requests.get(pdf_download_url, timeout=5)
                        if pdf_response.status_code == 200:
                            st.download_button(
                                label="📥 Download Summary Report PDF",
                                data=pdf_response.content,
                                file_name=f"NyayaMitra_Summary_{summary_result['case_id']}.pdf",
                                mime="application/pdf"
                            )
                    except:
                        pass
    elif not doc_file and summarize_btn:
        st.warning("Please upload a PDF document first.")


# --- ROUTE 3: ADMIN CASE RECORDS ---
elif menu == "📊 Admin Case Records":
    st.subheader("📊 Administrative Case Dashboard")
    st.write("Review, query, audit previous consultations, and export histories to spreadsheets.")
    
    # Search controls
    search_q = st.text_input("🔍 Search cases by keywords (e.g., Landlord, BNS, Cyber, property):", "")
    
    # Refresh button
    refresh_col1, refresh_col2 = st.columns([1, 6])
    with refresh_col1:
        refresh_btn = st.button("🔄 Refresh Data", use_container_width=True)
    
    # Query database from API
    try:
        url = f"{BACKEND_URL}/api/cases"
        if search_q.strip():
            url += f"?q={search_q}"
            
        res = requests.get(url, timeout=10)
        if res.status_code == 200:
            cases_data = res.json()["cases"]
            
            if not cases_data:
                st.info("No cases matching the query found in history.")
            else:
                # Build simplified display dataframe
                records = []
                for case in cases_data:
                    records.append({
                        "ID": case["id"],
                        "Query Summary": case["query"][:80] + ("..." if len(case["query"]) > 80 else ""),
                        "Attached Document": case["source_pdf"] if case["source_pdf"] else "None",
                        "Timestamp": case["timestamp"]
                    })
                
                df = pd.DataFrame(records)
                st.dataframe(df, use_container_width=True, hide_index=True)
                
                # Export options
                st.markdown("### Export Actions")
                export_col1, export_col2 = st.columns(2)
                
                with export_col1:
                    # Export CSV link calling FastAPI
                    csv_export_url = f"{BACKEND_URL}/api/cases/export/csv"
                    if search_q.strip():
                        csv_export_url += f"?q={search_q}"
                    
                    csv_res = requests.get(csv_export_url)
                    if csv_res.status_code == 200:
                        st.download_button(
                            label="📥 Export Searched Records to CSV",
                            data=csv_res.content,
                            file_name="nyaya_mitra_cases_export.csv",
                            mime="text/csv",
                            use_container_width=True
                        )
                
                with export_col2:
                    st.write("") # Spacer
                
                # Case Inspector Details
                st.markdown("---")
                st.subheader("🔍 Case Inspector")
                
                selected_id = st.selectbox(
                    "Select Case ID to review in detail:",
                    df["ID"].tolist()
                )
                
                if selected_id:
                    # Find case
                    target_case = next((c for c in cases_data if c["id"] == selected_id), None)
                    if target_case:
                        col_meta1, col_meta2 = st.columns(2)
                        with col_meta1:
                            st.write(f"**Timestamp:** {target_case['timestamp']}")
                            st.write(f"**Document Context:** {target_case['source_pdf'] if target_case['source_pdf'] else 'None'}")
                        with col_meta2:
                            # Direct PDF download
                            case_pdf_url = f"{BACKEND_URL}/api/cases/{selected_id}/download-pdf"
                            pdf_res = requests.get(case_pdf_url)
                            if pdf_res.status_code == 200:
                                st.download_button(
                                    label="📥 Download This Analysis as PDF",
                                    data=pdf_res.content,
                                    file_name=f"legal_analysis_{selected_id}.pdf",
                                    mime="application/pdf",
                                    key=f"dl_btn_{selected_id}"
                                )
                                
                            # Delete button
                            if st.button("🗑️ Delete Case From DB", key=f"del_btn_{selected_id}"):
                                del_res = requests.delete(f"{BACKEND_URL}/api/cases/{selected_id}")
                                if del_res.status_code == 200:
                                    st.success(f"Case {selected_id} deleted successfully.")
                                    st.rerun()
                        
                        st.markdown(
                            f"""
                            <div class='section-card' style='background-color: rgba(255, 255, 255, 0.02);'>
                                <h4 style='color: #ECC94B;'>Submitted Query</h4>
                                <p style='font-style: italic; white-space: pre-wrap;'>{target_case['query']}</p>
                            </div>
                            """,
                            unsafe_allow_html=True
                        )
                        
                        st.write("**Full Analysis Report:**")
                        render_styled_cards(target_case['analysis'])
        else:
            st.error("Failed to load cases from FastAPI backend.")
    except Exception as e:
        st.error(f"Error connecting to backend server database: {e}")
