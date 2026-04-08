from fpdf import FPDF
import re
import json
from typing import Dict, Any, Union, List
import os

def create_pdf(
    fdata: Union[str, Dict[str, Any]], 
    filename: str, 
    input_dict: Dict[str, Any], 
    font_path: str, 
    fsize: Union[int, str]
) -> None:
    """
    Generate a PDF exam paper from structured JSON question data.

    Args:
        fdata: Dictionary containing question data or a JSON string.
        filename: Base name for the output file (without .pdf).
        input_dict: Metadata containing grade, subject, marks, and question counts.
        font_path: Path to custom font (placeholder for future extension).
        fsize: Base font size for the document.
    """
    
    # --- 1. Data Sanitization ---
    # Ensure fdata is a dictionary for processing
    if isinstance(fdata, str):
        try:
            fdata = json.loads(fdata)
        except (json.JSONDecodeError, TypeError):
            print("Error: fdata passed to create_pdf is a string and could not be parsed.")
            return

    # --- 2. PDF Initialization ---
    pdf = FPDF()
    pdf.add_page()
    
    # Defaulting to Arial; ensuring fsize is an integer for consistent rendering
    font_family = "Arial"
    try:
        base_size = int(fsize)
    except (ValueError, TypeError):
        base_size = 12

    # --- 3. Header Section Rendering ---
    # Title
    pdf.set_font(font_family, 'B', base_size + 4)
    pdf.cell(0, 10, "Summative Assessment", ln=True, align='C')
    
    # Grade and Subject
    pdf.set_font(font_family, '', base_size)
    pdf.cell(0, 10, f"Grade: {input_dict.get('grade', 'N/A')}", ln=True, align='C')
    pdf.cell(0, 10, f"Subject: {str(input_dict.get('subject', '')).capitalize()}", ln=True, align='C')
    
    # Marks Distribution
    pdf.cell(95, 10, f"Full Marks: {input_dict.get('fm', 0)}", align='L')
    pdf.cell(95, 10, f"Pass Marks: {input_dict.get('pm', 0)}", ln=True, align='R')
    
    # Divider Line
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(5)

    #extracts all the questions
    all_questions: List[Dict[str, Any]] = fdata.get("questions", []) if isinstance(fdata, dict) else []

    #helper function which counts questions
    def get_actual_count(q_type):
        return len([q for q in all_questions if str(q.get("type", "")).strip().upper() == q_type.upper()])

    # --- 4. Section Definitions ---
    # Map internal types to user-friendly labels and calculate marks per section
    sections = [
        {
            "type": "MCQ", 
            "label": f"Section A: Multiple Choice Questions ({get_actual_count('MCQ')} x 1 = {get_actual_count('MCQ') * 1})"
        },
        {
            "type": "VSQ", 
            "label": f"Section B: Very Short Answer Questions ({get_actual_count('VSQ')} x 1 = {get_actual_count('VSQ') * 1})"
        },
        {
            "type": "SQ",  
            "label": f"Section C: Short Answer Questions ({get_actual_count('SQ')} x 2 = {get_actual_count('SQ') * 2})"
        },
        {
            "type": "LQ",  
            "label": f"Section D: Long Answer Questions ({get_actual_count('LQ')} x 4 = {get_actual_count('LQ') * 4})"
        }
    ]
    q_counter = 1

    # --- 5. Question Rendering Loop ---
    for sec in sections:
        # Filter questions matching the current section type (case-insensitive)
        sec_qs = [
            q for q in all_questions 
            if isinstance(q, dict) and 
            str(q.get("type", "")).strip().upper() == sec["type"].upper()
        ]

        if sec_qs:
            # Render Section Header
            pdf.set_font(font_family, 'B', base_size)
            pdf.cell(0, 10, sec['label'], ln=True, align='L')
            pdf.ln(3)

            for q in sec_qs:
                pdf.set_font(font_family, '', base_size)
                raw_text = q.get('question', 'Question text missing')
                marks = q.get('marks', 1)

                # --- 5a. Logic for Subparts (Regex split) ---
                # Detects patterns like (a) or (i)
                parts = re.split(r'(\([a-z]\)\s*|\([ivx]+\)\s*)', raw_text)
                
                if len(parts) > 1:
                    intro = parts[0].strip()
                    pdf.multi_cell(0, 8, f"Q{q_counter}. {intro} [{marks}]", align='L')
                    
                    # Iterate through identified sub-markers and their text
                    for idx in range(1, len(parts), 2):
                        marker = parts[idx].strip()
                        content = parts[idx+1].strip() if (idx + 1) < len(parts) else ""
                        pdf.set_x(20)
                        pdf.multi_cell(170, 7, f"{marker} {content}", align='L')
                else:
                    pdf.multi_cell(0, 8, f"Q{q_counter}. {raw_text} [{marks}]", align='L')
                
                # --- 5b. MCQ Options Logic ---
                options = q.get("options", [])
                if sec['type'] == "MCQ" and isinstance(options, list):
                    for j, opt in enumerate(options):
                        pdf.set_x(20)
                        # Handle both dictionary objects and raw strings for options
                        opt_str = opt.get('text', str(opt)) if isinstance(opt, dict) else str(opt)
                        pdf.cell(170, 7, f"{chr(65+j)}) {opt_str.strip()}", ln=True)
                
                pdf.ln(4)
                q_counter += 1
    # --- 6. Export ---
    pdf.output(f"{filename}.pdf")

def create_social_pdf(fdata: Union[str, Dict[str, Any]], 
                      base_filename: str):

    """
    Generate a Nepali-language social studies PDF.
    Uses Noto Sans Devanagari font and Nepali numeral formatting.
    """

    #choosing the export path
    output_dir = os.path.join(os.getcwd(), "static") 
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    #filename
    filename = f"{base_filename}.pdf"
    output_path = os.path.join(output_dir, filename)

    #nepali numbers
    def to_nepali_num(number):
        nepali_digits = ['०', '१', '२', '३', '४', '५', '६', '७', '८', '९']
        return ''.join(nepali_digits[int(digit)] for digit in str(number))

    # Clean and Parse LLM Response
    if isinstance(fdata, str):
        cleaned_str = re.sub(r'```json|```', '', fdata).strip()
        try:
            data = json.loads(cleaned_str)
        except:
            return None
    else:
        data = fdata

    questions_list = data.get('questions', [])

    pdf = FPDF()
    pdf.add_page()

    # Font Setup - using your specific variable font file
    font_path = "/home/shresthasasheem/Desktop/adhayan_hackathon_2/fonts/NotoSansDevanagari-VariableFont_wdth,wght.ttf"
    if not os.path.exists(font_path):
        print("Font file missing!")
        return None

    pdf.add_font("NotoSans", style="", fname=font_path)
    pdf.add_font("NotoSans", style="B", fname=font_path)

    # Header
    pdf.set_font("NotoSans", style="B", size=16)
    pdf.cell(0, 10, "सामाजिक अध्ययन तथा मानव मूल्य शिक्षा", ln=True, align='C')
    pdf.ln(5)

    # sections
    sections_map = [
        {"id": "समूह (क) — धेरै छोटो उत्तर आउने प्रश्नहरू", "marks": 1},
        {"id": "समूह (ख) — छोटो उत्तर आउने प्रश्नहरू", "marks": 3},
        {"id": "खण्ड (ग) — लामो उत्तर आउने प्रश्नहरू", "marks": 5}
    ]

    global_q_count = 1 
    for section in sections_map:
        # Filter questions matching the specific Nepali section name
        current_qs = [q for q in questions_list if q.get('type', '').strip() == section["id"].strip()]
        
        if not current_qs: 
            continue
            
        pdf.ln(5)
        pdf.set_font("NotoSans", style="B", size=13)
        header = f"{section['id']} ({to_nepali_num(section['marks'])} x {to_nepali_num(len(current_qs))} = {to_nepali_num(len(current_qs)*section['marks'])})"
        pdf.multi_cell(0, 10, header)
        pdf.ln(2)

        for q in current_qs:
            pdf.set_font("NotoSans", size=12)
            txt = f"{to_nepali_num(global_q_count)}. {q.get('question', '')} ({to_nepali_num(q.get('marks', section['marks']))})"
            pdf.multi_cell(0, 8, txt)
            pdf.ln(2)
            global_q_count += 1

    pdf.output(output_path)
    return filename

def create_custom(fdata: Union[str, Dict], filename: str, input_dict: Dict):

    """
    Generate a custom-format exam PDF supporting both English and Nepali text.
    Uses Noto Sans Devanagari font for Unicode/Devanagari compatibility.
    """

    # 1. Parse JSON if it's a string
    if isinstance(fdata, str):
        cleaned_str = re.sub(r'```json|```', '', fdata).strip()
        data = json.loads(cleaned_str)
    else:
        data = fdata

    all_questions = data.get('questions', [])
    
    #initialization
    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)
    
    # Path to your font
    font_path = "fonts/NotoSansDevanagari-VariableFont_wdth,wght.ttf"
    
    # Add the font so FPDF can use it for Nepali characters
    pdf.add_font("NotoSans", style="", fname=font_path)
    pdf.add_font("NotoSans", style="B", fname=font_path)
    
    # for neplai
    font_main = "NotoSans"
    
    # Header Section
    pdf.set_font(font_main, 'B', 16)
    pdf.cell(0, 10, "Terminal Examination", ln=True, align='C')
    pdf.set_font(font_main, 'B', 12)
    pdf.cell(0, 8, f"Subject: {str(input_dict.get('subject', '')).upper()}", ln=True, align='C')
    pdf.cell(0, 8, f"Grade: {input_dict.get('grade', 'N/A')}", ln=True, align='C')
    pdf.ln(5)
    
    # Marks/Time
    pdf.set_font(font_main, '', 11)
    pdf.cell(95, 8, f"Full Marks: {input_dict.get('fm', 100)}", border='T')
    pdf.cell(95, 8, f"Time: 3 Hours", border='T', ln=True, align='R')
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(5)

    # Section Logic
    section_config = [
        {"type": "MCQ", "title": "Section A: Multiple Choice Questions (1 Mark Each)"},
        {"type": "VSQ", "title": "Section B: Very Short Answer Questions (1 Mark Each)"},
        {"type": "SQ",  "title": "Section C: Short Answer Questions (2 Marks Each)"},
        {"type": "LQ",  "title": "Section D: Long Answer Questions / Case Studies (4 Marks Each)"}
    ]

    q_num = 1
    #setting sections
    for sec in section_config:
        qs = [q for q in all_questions if q.get('type') == sec['type']]
        if not qs: continue

        #setting requirements
        pdf.set_font(font_main, 'B', 12)
        pdf.set_fill_color(240, 240, 240)
        pdf.cell(0, 10, f"  {sec['title']}", ln=True, fill=True)
        pdf.ln(2)

        for q in qs:
            #question writting in pdf
            pdf.set_font(font_main, '', 11)
            q_text = q.get('question', '')
            marks = q.get('marks', '')

            # Split subparts (e.g., "Analyze the climate. (a) Define Terai. (b) Compare...")
            parts = re.split(r'(\([a-z]\)|\([ivx]+\))', q_text)
            
            if len(parts) > 1:
                pdf.multi_cell(0, 7, f"{q_num}. {parts[0].strip()} [{marks}]")
                for i in range(1, len(parts), 2):
                    pdf.set_x(20)
                    pdf.multi_cell(170, 7, f"{parts[i]} {parts[i+1].strip()}")
            else:
                pdf.multi_cell(0, 7, f"{q_num}. {q_text} [{marks}]")

            # MCQ Options
            if q.get('type') == "MCQ" and 'options' in q:
                pdf.set_x(20)
                for idx, opt in enumerate(q['options']):
                    pdf.cell(85, 7, f"{chr(97+idx)}) {opt}")
                    if idx % 2 != 0: pdf.ln(7); pdf.set_x(20)
                pdf.ln(2)

            pdf.ln(4)
            q_num += 1

    output_path = f"{filename}.pdf"
    pdf.output(output_path)
    return output_path