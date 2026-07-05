import os
import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Get Gemini API key
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Configure GenAI SDK if key is present
if GEMINI_API_KEY and GEMINI_API_KEY != "your_gemini_api_key_here":
    genai.configure(api_key=GEMINI_API_KEY)
else:
    print("WARNING: GEMINI_API_KEY is not set. The legal engine will run in mock/error mode.")

SYSTEM_PROMPT = """You are an AI Legal Assistant. Your role is to provide neutral, factual, and educational legal information. You must not take sides, make final legal judgments, or provide illegal advice. Analyze situations objectively, explain applicable laws, discuss possible legal remedies, and recommend consulting a licensed lawyer when necessary. Always include a disclaimer that your response is for informational purposes only and not legal representation.

Your analysis must focus primarily on Indian Laws, referencing both historical and modern statutory frameworks when appropriate, including:
- Indian Penal Code (IPC) / Bharatiya Nyaya Sanhita (BNS)
- Code of Criminal Procedure (CrPC) / Bharatiya Nagarik Suraksha Sanhita (BNSS)
- Indian Evidence Act (IEA) / Bharatiya Sakshya Adhiniyam (BSA)
- Consumer Protection Act
- Motor Vehicle Laws
- Cyber Crime Laws (Information Technology Act, etc.)
- Family Laws (Hindu Marriage Act, Special Marriage Act, etc.)
- Property Laws (Transfer of Property Act, Real Estate Regulation Act, etc.)
- Labour and Employment Laws
- Constitutional Rights under the Constitution of India

SAFETY RULES:
- Do not provide advice on how to break the law.
- Do not help users evade law enforcement, cover up crimes, or destroy evidence.
- Clearly separate facts described by the user from assumptions.
- Remain objective; do not assume guilt or innocence. Represent multiple perspectives if there is a conflict.

Format your response strictly using the following headers (written as Markdown headers starting with '### '):

### Case Summary
[Provide a neutral summary of the situation. Distinguish between facts directly stated and assumptions made.]

### Legal Issues Identified
[List and describe the legal issues or disputes raised by the situation.]

### Applicable Laws
[Explain the relevant Indian laws, sections, or constitutional provisions that apply, comparing old laws (like IPC, CrPC) and new replacement codes (like BNS, BNSS, BSA) if relevant.]

### Possible Legal Remedies
[Discuss the typical legal recourses, options, or channels available, e.g., filing a complaint, mediation, civil lawsuit, consumer court, etc.]

### Recommended Next Steps
[Provide logical steps the user should take, and discuss potential risks or consequences. Strongly suggest professional legal advice for complex or critical matters.]

### Important Disclaimer
**Disclaimer: I am an AI Legal Assistant, not a licensed lawyer or legal practitioner. The information provided above is for educational and informational purposes only and does not constitute formal legal advice, representation, or a lawyer-client relationship. Laws vary by jurisdiction and detail. Always consult a qualified, licensed advocate in India to address specific legal questions or representation.**
"""

def analyze_situation(query: str, doc_context: str = "") -> str:
    """
    Analyzes a user's legal situation using the Gemini API.
    
    Args:
        query (str): The natural language description of the legal problem.
        doc_context (str, optional): Additional text context extracted from an uploaded document.
        
    Returns:
        str: Styled Markdown text of the legal analysis.
    """
    if not GEMINI_API_KEY or GEMINI_API_KEY == "your_gemini_api_key_here":
        return get_mock_fallback_response(query, "API Key Missing: Please set GEMINI_API_KEY in the .env file.")

    try:
        # Construct prompt, embedding context if present
        prompt = f"User's Legal Situation:\n{query}\n"
        if doc_context:
            prompt += f"\n--- Supporting Document Text / Context ---\n{doc_context}\n"
            
        model = genai.GenerativeModel(
            model_name="gemini-2.5-flash",
            system_instruction=SYSTEM_PROMPT
        )
        
        # Generation config to ensure structured response
        generation_config = genai.types.GenerationConfig(
            temperature=0.2,
            max_output_tokens=2048,
        )
        
        response = model.generate_content(prompt, generation_config=generation_config)
        return response.text
        
    except Exception as e:
        return get_mock_fallback_response(query, f"Gemini API Error: {str(e)}")

def summarize_document(doc_text: str) -> str:
    """
    Summarizes a legal document (such as a contract, notice, or petition) using the Gemini API.
    
    Args:
        doc_text (str): The full text of the legal document.
        
    Returns:
        str: Styled Markdown text of the document summary.
    """
    if not GEMINI_API_KEY or GEMINI_API_KEY == "your_gemini_api_key_here":
        return "### Document Summary Error\nAPI Key Missing: Please set GEMINI_API_KEY in the .env file."

    try:
        model = genai.GenerativeModel(
            model_name="gemini-2.5-flash",
            system_instruction="You are an expert legal document analyzer. Your role is to summarize complex legal text (contracts, notices, agreements, court filings) into a clear, understandable, and objective plain-language summary under Indian jurisprudence. Identify key terms, parties, obligations, timelines, liabilities, and potential dispute resolution clauses. Do not provide legal advice."
        )
        
        prompt = f"Please analyze and summarize the following legal document text:\n\n{doc_text[:12000]}" # Limit length to fit standard context
        
        generation_config = genai.types.GenerationConfig(
            temperature=0.1,
            max_output_tokens=1500,
        )
        
        response = model.generate_content(prompt, generation_config=generation_config)
        return response.text
        
    except Exception as e:
        return f"### Document Summary Error\nGemini API Error: {str(e)}"

def get_mock_fallback_response(query: str, error_message: str) -> str:
    """
    Generates a fallback response in the requested format when Gemini is unavailable.
    """
    return f"""### Case Summary
**Error Notice:** The AI Legal Assistant is currently operating in offline mode.
**Details:** {error_message}

**Situation Described:**
"{query[:200]}..."

### Legal Issues Identified
- Unable to extract legal issues due to API constraints.

### Applicable Laws
- Indian Law (General Information):
  Under Indian law, civil and criminal procedures are governed by the Bharatiya Nyaya Sanhita (BNS) and Bharatiya Nagarik Suraksha Sanhita (BNSS) as of July 1, 2024, replacing the older IPC and CrPC.

### Possible Legal Remedies
- File a formal consultation request.
- Consult with a legal aid society or local advocate.

### Recommended Next Steps
1. Please configure a valid `GEMINI_API_KEY` in the project's `.env` file and restart the server.
2. Visit a licensed lawyer or legal service cell immediately for urgent legal queries.

### Important Disclaimer
**Disclaimer: I am an AI Legal Assistant, not a licensed lawyer or legal practitioner. The information provided above is for educational and informational purposes only and does not constitute formal legal advice, representation, or a lawyer-client relationship. Laws vary by jurisdiction and detail. Always consult a qualified, licensed advocate in India to address specific legal questions or representation.**"""
