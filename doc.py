import json
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt
from docx.oxml.ns import qn
import re

def create_docx(json_data, filename, input_dict, font_name='Arial', font_size=12):
    # --- 1. DATA SANITIZATION (Fixes the 'str' object error) ---
    if isinstance(json_data, str):
        try:
            json_data = json.loads(json_data)
        except (json.JSONDecodeError, TypeError):
            print("Error: json_data passed to create_docx is a string and could not be parsed.")
            return

    # Initialize the Document
    doc = Document()
    base_size = int(font_size)
    
    # 2. --- Header Logic ---
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("Summative Assessment")
    run.bold = True
    run.font.size = Pt(base_size + 4)

    info = doc.add_paragraph()
    info.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subject_display = str(input_dict.get('subject', '')).capitalize()
    run = info.add_run(f"Grade: {input_dict.get('grade')} | Subject: {subject_display}")
    run.bold = True
    run.font.size = Pt(base_size + 2)

    marks_para = doc.add_paragraph()
    fm = input_dict.get('fm', 50)
    pm = input_dict.get('pm', 18)
    marks_run = marks_para.add_run(f"Full Marks: {fm} \t\t\t\t\t\t\t Pass Marks: {pm}")
    marks_run.bold = True
    
    # 3. --- Section Definitions ---
    sections_def = [
        {"type": "MCQ", "label": "Section A: Multiple Choice Questions", "m": 1},
        {"type": "VSQ", "label": "Section B: Very Short Answer Questions", "m": 1},
        {"type": "SQ",  "label": "Section C: Short Answer Questions", "m": 2},
        {"type": "LQ",  "label": "Section D: Long Answer Questions", "m": 4}
    ]

    all_questions = json_data.get('questions', [])

    for sec in sections_def:
        sec_qs = [q for q in all_questions if q.get('type') == sec['type']]
        
        if not sec_qs:
            continue

        # Section Header
        sec_para = doc.add_paragraph()
        sec_label = f"{sec['label']} ({len(sec_qs)} x {sec['m']} = {len(sec_qs)*sec['m']})"
        sec_run = sec_para.add_run(sec_label)
        sec_run.bold = True
        sec_run.underline = True
        sec_para.space_before = Pt(12)

        for i, q in enumerate(sec_qs, 1):
            q_para = doc.add_paragraph()
            q_para.paragraph_format.space_before = Pt(6)
            
            # Question Text
            marks = q.get('marks', sec['m'])
            q_text = f"{i}. {q.get('question')} [{marks}]"
            q_para.add_run(q_text)

            # Options for MCQ
            if sec['type'] == "MCQ":
                options = q.get('options', [])
                for idx, option in enumerate(options):
                    prefix = chr(65 + idx) # A, B, C, D
                    opt_para = doc.add_paragraph()
                    opt_para.paragraph_format.left_indent = Pt(36)
                    opt_para.add_run(f"{prefix}. {str(option).strip()}")
                    opt_para.paragraph_format.space_after = Pt(0)

    # 4. --- Save Logic ---
    clean_filename = filename.replace('.pdf', '').replace('.docx', '')
    final_path = f"{clean_filename}.docx"
    doc.save(final_path)

def create_docx_social(json_data, filename, input_dict, font_size=12):
    #Data Sanitization
    if isinstance(json_data, str):
        try:
            json_data = json.loads(json_data)
        except (json.JSONDecodeError, TypeError):
            print("Error: json_data parsing failed.")
            return

    doc = Document()
    base_size = int(font_size)

    #set font to Noto Sans Devanagari
    def set_font_noto(run):
        run.font.name = 'Noto Sans Devanagari'
        r = run._element
        r.rPr.rFonts.set(qn('w:eastAsia'), 'Noto Sans Devanagari')
        r.rPr.rFonts.set(qn('w:ascii'), 'Noto Sans Devanagari')
        r.rPr.rFonts.set(qn('w:hAnsi'), 'Noto Sans Devanagari')

    #header
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("एकाइगत मूल्याङ्कन (Summative Assessment)")
    run.bold = True
    run.font.size = Pt(base_size + 4)
    set_font_noto(run)

    info = doc.add_paragraph()
    info.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = info.add_run(f"कक्षा: {input_dict.get('grade')} | विषय: सामाजिक अध्ययन तथा मानव मूल्य शिक्षा")
    run.bold = True
    run.font.size = Pt(base_size + 2)
    set_font_noto(run)

    marks_para = doc.add_paragraph()
    fm = input_dict.get('fm', 50)
    pm = input_dict.get('pm', 18)
    marks_run = marks_para.add_run(f"पूर्णाङ्क: {fm} \t\t\t\t\t\t\t उत्तीर्णाङ्क: {pm}")
    marks_run.bold = True
    set_font_noto(marks_run)

    #Sections
    sections_def = [
        {"type": "समूह (क) — धेरै छोटो उत्तर आउने प्रश्नहरू", "m": 1},
        {"type": "समूह (ख) — छोटो उत्तर आउने प्रश्नहरू", "m": 3},
        {"type": "खण्ड (ग) — लामो उत्तर आउने प्रश्नहरू", "m": 5}
    ]

    all_questions = json_data.get('questions', [])

    for sec in sections_def:
        sec_qs = [q for q in all_questions if q.get('type') == sec['type']]
        
        if not sec_qs:
            continue

        # सेक्सन हेडर
        sec_para = doc.add_paragraph()
        total_marks = len(sec_qs) * sec['m']
        sec_label = f"{sec['type']} ({len(sec_qs)} x {sec['m']} = {total_marks})"
        sec_run = sec_para.add_run(sec_label)
        sec_run.bold = True
        sec_run.underline = True
        sec_para.space_before = Pt(12)
        set_font_noto(sec_run)

        # प्रश्नहरू
        for i, q in enumerate(sec_qs, 1):
            q_para = doc.add_paragraph()
            q_para.paragraph_format.space_before = Pt(6)
            
            marks = q.get('marks', sec['m'])
            q_text = f"{i}. {q.get('question')} [{marks}]"
            q_run = q_para.add_run(q_text)
            set_font_noto(q_run)

    #Save
    clean_filename = filename.replace('.pdf', '').replace('.docx', '')
    final_path = f"{clean_filename}.docx"
    doc.save(final_path)
    print(f"सामाजिक विषयको फाइल {final_path} मा सुरक्षित गरियो।")

def create_custom_docx(fdata, filename, input_dict):
    """
    Generates a professional DOCX exam paper with Noto Sans Devanagari support.
    """
    # 1. Parse JSON if it's a string
    if isinstance(fdata, str):
        cleaned_str = re.sub(r'```json|```', '', fdata).strip()
        data = json.loads(cleaned_str)
    else:
        data = fdata

    all_questions = data.get('questions', [])
    doc = Document()
    
    # Define Font Name
    custom_font = "Noto Sans Devanagari"

    def set_run_font(run, size, bold=False):
        run.font.name = custom_font
        run.font.size = Pt(size)
        run.bold = bold
        run._element.rPr.rFonts.set(qn('w:cs'), custom_font)

    # --- 2. Header Section ---
    header_title = doc.add_paragraph()
    header_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = header_title.add_run("Terminal Examination")
    set_run_font(run, 16, True)

    sub_header = doc.add_paragraph()
    sub_header.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = sub_header.add_run(f"Subject: {str(input_dict.get('subject', '')).upper()}\n")
    set_run_font(run, 12, True)
    run = sub_header.add_run(f"Grade: {input_dict.get('grade', 'X')}")
    set_run_font(run, 12, True)

    # Marks and Time Table
    table = doc.add_table(rows=1, cols=2)
    table.width = Pt(450)
    cells = table.rows[0].cells
    
    run_fm = cells[0].paragraphs[0].add_run(f"Full Marks: {input_dict.get('fm', 100)}")
    set_run_font(run_fm, 11)
    
    run_time = cells[1].paragraphs[0].add_run(f"Time: 3 Hours")
    set_run_font(run_time, 11)
    cells[1].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.RIGHT

    doc.add_paragraph("_" * 60)

    # --- 3. Section & Question Logic ---
    section_config = [
        {"type": "MCQ", "title": "Section A: Multiple Choice Questions (1 Mark Each)"},
        {"type": "VSQ", "title": "Section B: Very Short Answer Questions (1 Mark Each)"},
        {"type": "SQ",  "title": "Section C: Short Answer Questions (2 Marks Each)"},
        {"type": "LQ",  "title": "Section D: Long Answer Questions / Case Studies (4 Marks Each)"}
    ]

    q_num = 1
    for sec in section_config:
        qs = [q for q in all_questions if q.get('type') == sec['type']]
        if not qs: continue

        sec_para = doc.add_paragraph()
        run = sec_para.add_run(f"\n{sec['title']}")
        set_run_font(run, 12, True)

        for q in qs:
            q_text = q.get('question', '')
            marks = q.get('marks', '')
            parts = re.split(r'(\([a-z]\)|\([ivx]+\))', q_text)
            
            p = doc.add_paragraph()
            if len(parts) > 1:
                run_stem = p.add_run(f"{q_num}. {parts[0].strip()} ")
                set_run_font(run_stem, 11)
                run_m = p.add_run(f"[{marks}]")
                set_run_font(run_m, 11, True)
                
                for i in range(1, len(parts), 2):
                    sub_p = doc.add_paragraph()
                    sub_p.paragraph_format.left_indent = Pt(36)
                    run_sub = sub_p.add_run(f"{parts[i]} {parts[i+1].strip()}")
                    set_run_font(run_sub, 11)
            else:
                run_q = p.add_run(f"{q_num}. {q_text} ")
                set_run_font(run_q, 11)
                run_m = p.add_run(f"[{marks}]")
                set_run_font(run_m, 11, True)

            if q.get('type') == "MCQ" and 'options' in q:
                opt_para = doc.add_paragraph()
                opt_para.paragraph_format.left_indent = Pt(36)
                for idx, opt in enumerate(q['options']):
                    run_opt = opt_para.add_run(f"{chr(97+idx)}) {opt}      ")
                    set_run_font(run_opt, 11)
                    if (idx + 1) % 2 == 0:
                        opt_para.add_run("\n")

            q_num += 1

    # --- 4. Save ---
    output_path = f"{filename}.docx"
    doc.save(output_path)
    return output_path
