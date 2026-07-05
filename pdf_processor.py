import io
from pypdf import PdfReader
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

def extract_text_from_pdf(pdf_bytes: bytes) -> str:
    """
    Extracts text content from a PDF file provided as bytes.
    
    Args:
        pdf_bytes (bytes): The raw bytes of the PDF file.
        
    Returns:
        str: Extracted text content.
    """
    try:
        pdf_file = io.BytesIO(pdf_bytes)
        reader = PdfReader(pdf_file)
        text = ""
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
        return text.strip()
    except Exception as e:
        return f"Error extracting text from PDF: {str(e)}"

def parse_markdown_to_story(markdown_text: str, styles, story):
    """
    Parses a simple markdown-like response structure into reportlab flowables.
    """
    lines = markdown_text.split("\n")
    in_list = False
    
    for line in lines:
        line_strip = line.strip()
        if not line_strip:
            story.append(Spacer(1, 6))
            continue
            
        # Headers
        if line_strip.startswith("###"):
            story.append(Spacer(1, 8))
            header_text = line_strip.replace("###", "").strip()
            story.append(Paragraph(header_text, styles['LegalHeader3']))
            story.append(Spacer(1, 4))
        elif line_strip.startswith("##"):
            story.append(Spacer(1, 10))
            header_text = line_strip.replace("##", "").strip()
            story.append(Paragraph(header_text, styles['LegalHeader2']))
            story.append(Spacer(1, 6))
        elif line_strip.startswith("#"):
            story.append(Spacer(1, 12))
            header_text = line_strip.replace("#", "").strip()
            story.append(Paragraph(header_text, styles['LegalHeader1']))
            story.append(Spacer(1, 8))
        # Bullet list items
        elif line_strip.startswith("- ") or line_strip.startswith("* "):
            bullet_text = line_strip[2:].strip()
            # Clean bold markers inside bullets
            bullet_text = bullet_text.replace("**", "<b>").replace("__", "<b>")
            # Close bold tags if mismatch
            open_bolds = bullet_text.count("<b>")
            if open_bolds % 2 != 0:
                bullet_text += "</b>"
            else:
                bullet_text = bullet_text.replace("<b>", "<b>", 1).replace("<b>", "</b>", 1)  # alternate open/close if even
                # A simpler regex or loop is safer for multiple bolds, but reportlab accepts standard XML-like <b> & </b>
                # Let's do a quick replacement of double-asterisk pairs
                parts = bullet_text.split("<b>")
                reconstructed = ""
                for idx, part in enumerate(parts):
                    if idx % 2 == 1:
                        reconstructed += f"<b>{part}</b>"
                    else:
                        reconstructed += part
                bullet_text = reconstructed

            story.append(Paragraph(f"&bull; {bullet_text}", styles['LegalBullet']))
        # Regular text
        else:
            # Clean bold markers
            text = line_strip.replace("**", "<b>")
            parts = text.split("<b>")
            reconstructed = ""
            for idx, part in enumerate(parts):
                if idx % 2 == 1:
                    reconstructed += f"<b>{part}</b>"
                else:
                    reconstructed += part
            text = reconstructed
            
            # Identify disclaimers or warning indicators
            if "disclaimer" in text.lower() or "not a licensed lawyer" in text.lower():
                story.append(Paragraph(text, styles['LegalDisclaimerText']))
            else:
                story.append(Paragraph(text, styles['LegalBody']))
                
            story.append(Spacer(1, 4))

def generate_analysis_pdf(query: str, analysis: str, date_str: str = None) -> bytes:
    """
    Generates a professional legal report as a PDF in memory.
    
    Args:
        query (str): The original user query.
        analysis (str): The AI-generated analysis text.
        date_str (str, optional): The timestamp of the consultation. Defaults to current date.
        
    Returns:
        bytes: Raw PDF file bytes.
    """
    if not date_str:
        from datetime import datetime
        date_str = datetime.now().strftime("%B %d, %Y - %I:%M %p")
        
    pdf_buffer = io.BytesIO()
    
    # Establish document
    doc = SimpleDocTemplate(
        pdf_buffer,
        pagesize=letter,
        leftMargin=54,  # 0.75 in
        rightMargin=54,
        topMargin=54,
        bottomMargin=54
    )
    
    styles = getSampleStyleSheet()
    
    # Create custom professional styles (Navy/Slate palette)
    primary_color = colors.HexColor("#1A365D")   # Deep Navy
    secondary_color = colors.HexColor("#2B6CB0") # Slate Blue
    body_color = colors.HexColor("#2D3748")      # Charcoal
    bg_light = colors.HexColor("#EDF2F7")        # Light Gray
    border_color = colors.HexColor("#CBD5E0")    # Gray Border
    red_accent = colors.HexColor("#9B2C2C")      # Dark Crimson
    
    styles.add(ParagraphStyle(
        name='LegalDocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=24,
        leading=28,
        textColor=primary_color,
        alignment=0, # Left
        spaceAfter=15
    ))
    
    styles.add(ParagraphStyle(
        name='LegalSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#718096"),
        alignment=0,
        spaceAfter=20
    ))

    styles.add(ParagraphStyle(
        name='LegalHeader1',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=16,
        leading=20,
        textColor=primary_color,
        spaceBefore=14,
        spaceAfter=8,
        keepWithNext=True
    ))

    styles.add(ParagraphStyle(
        name='LegalHeader2',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=13,
        leading=16,
        textColor=secondary_color,
        spaceBefore=10,
        spaceAfter=6,
        keepWithNext=True
    ))

    styles.add(ParagraphStyle(
        name='LegalHeader3',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=14,
        textColor=secondary_color,
        spaceBefore=8,
        spaceAfter=4,
        keepWithNext=True
    ))

    styles.add(ParagraphStyle(
        name='LegalBody',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10.5,
        leading=15,
        textColor=body_color,
        spaceAfter=6
    ))

    styles.add(ParagraphStyle(
        name='LegalQuery',
        parent=styles['Normal'],
        fontName='Helvetica-Oblique',
        fontSize=10,
        leading=14,
        textColor=body_color
    ))

    styles.add(ParagraphStyle(
        name='LegalBullet',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10.5,
        leading=15,
        textColor=body_color,
        leftIndent=15,
        firstLineIndent=-10,
        spaceAfter=4
    ))

    styles.add(ParagraphStyle(
        name='LegalDisclaimerText',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9.5,
        leading=14,
        textColor=red_accent,
        spaceAfter=6
    ))

    story = []
    
    # Document Header
    story.append(Paragraph("AI LEGAL ASSISTANT", styles['LegalDocTitle']))
    story.append(Paragraph(f"Automated Informational Consultation Report &bull; Generated: {date_str}", styles['LegalSubtitle']))
    
    # Horizontal Divider Line
    divider = Table([[""]], colWidths=[504])
    divider.setStyle(TableStyle([
        ('LINEBELOW', (0,0), (-1,-1), 1.5, primary_color),
        ('BOTTOMPADDING', (0,0), (-1,-1), 0),
        ('TOPPADDING', (0,0), (-1,-1), 0)
    ]))
    story.append(divider)
    story.append(Spacer(1, 15))
    
    # User Query Section (Styled box)
    story.append(Paragraph("<b>Submitted Legal Situation:</b>", styles['LegalHeader3']))
    query_p = Paragraph(query, styles['LegalQuery'])
    query_table = Table([[query_p]], colWidths=[500])
    query_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), bg_light),
        ('BOX', (0,0), (-1,-1), 0.5, border_color),
        ('TOPPADDING', (0,0), (-1,-1), 10),
        ('BOTTOMPADDING', (0,0), (-1,-1), 10),
        ('LEFTPADDING', (0,0), (-1,-1), 12),
        ('RIGHTPADDING', (0,0), (-1,-1), 12),
    ]))
    story.append(query_table)
    story.append(Spacer(1, 15))
    
    # Analysis Title
    story.append(Paragraph("Legal Analysis & Guidance", styles['LegalHeader1']))
    story.append(Spacer(1, 5))
    
    # Parse and append the AI Analysis content
    parse_markdown_to_story(analysis, styles, story)
    
    # Build Document
    doc.build(story)
    
    pdf_bytes = pdf_buffer.getvalue()
    pdf_buffer.close()
    return pdf_bytes
