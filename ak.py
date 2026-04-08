from fpdf import FPDF
import json

def create_pdf_for_answer_key(fdata, save_path):

    """
    Generate a PDF answer key from structured question data.
 
    Each question is rendered with:
      - A shaded header showing question number and type
      - The question text
      - The correct answer (highlighted in blue)
      - A light horizontal rule separator
 
    Args:
        fdata     : Question data as a dict or JSON string.
        save_path : Full output file path (e.g. 'static/answer_key.pdf').
    """

    # --- SAFETY CHECK ---
    if isinstance(fdata, str):
        try:
            fdata = json.loads(fdata)
        except Exception as e:
            print(f"Error: Answer Key received a string it couldn't parse: {e}")
            return

    # 1. Initialize with fpdf2 (supports Unicode)
    pdf = FPDF(orientation='P', unit='mm', format='A4')
    
    # 2. Register the Fonts
    font_path = "fonts/NotoSansDevanagari-VariableFont_wdth,wght.ttf"
    
    # Registering as 'Noto' (You can name it whatever you like)
    pdf.add_font("Noto", style="", fname=font_path)
    pdf.add_font("Noto", style="B", fname=font_path) # You can map bold to the same file if needed
    
    pdf.add_page()
    
    margin_left = 20
    margin_right = 20
    pdf.set_margins(left=margin_left, top=20, right=margin_right)
    safe_width = 210 - margin_left - margin_right

    # 3. Set Font to 'Noto'
    pdf.set_font("Noto", 'B', 16)
    pdf.cell(safe_width, 10, "Assessment Answer Key / उत्तर कुञ्जी", ln=True, align='C')
    pdf.ln(10)

    questions = fdata.get('questions', []) if isinstance(fdata, dict) else []

    for i, q in enumerate(questions, 1):
        if not isinstance(q, dict): continue 

        pdf.set_x(margin_left)
        
        # --- Question Header ---
        pdf.set_font("Noto", 'B', 11) 
        pdf.set_fill_color(240, 240, 240)
        q_type = q.get('type', 'General')
        pdf.cell(safe_width, 8, f"Question {i} - {q_type}", ln=True, fill=True)
        
        # --- Question Text ---
        pdf.set_x(margin_left)
        pdf.set_font("Noto", '', 11)
        q_text = str(q.get('question', 'प्रश्न उपलब्ध छैन।'))
        pdf.multi_cell(safe_width, 7, f"Q: {q_text}")
        
        # --- Answer Text ---
        pdf.set_x(margin_left) 
        pdf.set_font("Noto", 'B', 11)
        pdf.set_text_color(0, 102, 204) 
        ans_text = str(q.get('answer', 'उत्तर दिइएको छैन।'))
        pdf.multi_cell(safe_width, 7, f"CORRECT ANSWER: {ans_text}")
        
        pdf.set_text_color(0, 0, 0)
        pdf.ln(8)
        
        pdf.set_draw_color(200, 200, 200)
        pdf.line(margin_left, pdf.get_y(), 210 - margin_right, pdf.get_y())
        pdf.ln(5)

    pdf.output(save_path)