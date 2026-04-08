#required modules
import os
import json
from flask import Flask, request, jsonify, render_template, send_from_directory
from dotenv import load_dotenv
from groq import Groq
import faiss
from fastembed import TextEmbedding
import numpy as np
import PyPDF2
from flask_cors import CORS
import re
import io

# custom modules
from prompt import create_prompt_CDC_science_678, custom_prompt, social_prompt_68
from filename import create_file_name
from qp import create_pdf, create_social_pdf,create_custom
from doc import create_docx, create_docx_social
from ak import create_pdf_for_answer_key

#to pull files from env
load_dotenv()

#initialing th flask
app = Flask(__name__, template_folder='templates', static_folder='static')
CORS(app)

#nesscessary variables
client = Groq(api_key=os.getenv('MY_API_KEY1'))
temp = float(os.getenv('tmp', 0.7))
pdfpath_science = os.getenv('pth')
pdfpath_soc = os.getenv('pdfpath')

embed_model = TextEmbedding("BAAI/bge-small-en-v1.5") 

#main function for generation
def call_groq(prompt, file1, file2=None):

    """
    Run a RAG pipeline over one or two PDFs, then generate JSON via Groq.
 
    Args:
        prompt : The full LLM prompt string.
        file1  : Path to a local PDF file (e.g. the textbook).
        file2  : Optional Flask FileStorage object uploaded by the user.
 
    Returns:
        Raw JSON string from the LLM.
    """

    #getting data from pdf
    def load_pdf_from_path(path):
        """Helper for local files in the 'pdfs' folder"""
        text_data = []
        try:
            with open(path, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    content = page.extract_text()
                    if content: text_data.append(content)
        except Exception as e:
            print(f"Error reading local PDF: {e}")
            return []
        return chunk_text(" ".join(text_data))
    
    # Internal helper  
    def load_pdf_from_memory(file_storage):
        text_data = []
        try:
            # Crucial: Read bytes and wrap in BytesIO
            stream = io.BytesIO(file_storage.read())
            reader = PyPDF2.PdfReader(stream)
            for page in reader.pages:
                content = page.extract_text()
                if content:
                    text_data.append(content)
            # Reset stream so it can be read again if needed
            file_storage.seek(0)
        except Exception as e:
            print(f"Error reading PDF: {e}")
            return []
        return chunk_text(" ".join(text_data))

    def chunk_text(text, chunk_size=500, overlap=50):
        words = text.split()
        return [" ".join(words[i:i + chunk_size]) for i in range(0, len(words), chunk_size - overlap) if len(words[i:i + chunk_size]) > 10]

    def get_embeddings(texts):
        # Assumes your embed_model is initialized globally
        return np.array(list(embed_model.embed(texts))).astype('float32')

    # --- RAG Logic ---
    all_chunks = []
    
    # Check File 1
    if file1 and os.path.exists(file1):
            all_chunks.extend(load_pdf_from_path(file1))
        
    # Check File 2
    if file2 and hasattr(file2, 'filename') and file2.filename != '':
        all_chunks.extend(load_pdf_from_memory(file2))

    #retrieving context from vector similarity search
    context = ""
    if all_chunks:
        embeddings = get_embeddings(all_chunks)
        faiss.normalize_L2(embeddings)
        index = faiss.IndexFlatIP(embeddings.shape[1])
        index.add(embeddings)
        
        q_vec = get_embeddings([prompt[:100]]) 
        faiss.normalize_L2(q_vec)
        _, indices = index.search(q_vec, k=3)
        context = "\n\n".join([all_chunks[i] for i in indices[0]])

    # --- Generation ---
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": "You are an exam generator. Output ONLY valid JSON."},
            {"role": "user", "content": f"Context: {context}\n\nTask: {prompt}"}
        ],
        response_format={"type": "json_object"}
    )
    return response.choices[0].message.content

#creates the custom resopnse from LLM
def custom_qp(prompt):

    """
    Generate a custom question paper JSON directly from a prompt (no RAG).
 
    Args:
        prompt : The full LLM prompt string.
 
    Returns:
        Parsed question data as a Python dict.
    """

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": "You are a professional exam generator. Output ONLY a valid JSON object. Do not include introductory text."},
            {"role": "user", "content": prompt}
        ],
        response_format={"type": "json_object"} # Force JSON mode
    )
    
    content = response.choices[0].message.content
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        # Fallback: Clean string if model returns markdown blocks
        cleaned_str = re.sub(r'```json|```', '', content).strip()
        return json.loads(cleaned_str)

#html connection
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/generate', methods=['POST'])
def generate_handler():

    """
    Handle a question paper generation request.
 
    Expects multipart/form-data with fields for mode, subject, grade,
    difficulty, format, marks, topics, export formats, and question counts.
    An optional PDF context file may also be uploaded.
 
    Returns:
        JSON with {"success": True, "file_url": "..."} on success,
        or {"success": False, "error": "..."} on failure.
    """

    #for request
    data = request.form
    pdf_file = request.files.get('pdf_context')
    
    try:
        # Handle PDF Upload
        pdf_text_book = request.files.get('pdf_context')
        temp_path = None
        if pdf_file:
            if not os.path.exists('RAG'): os.makedirs('RAG')
            temp_path = os.path.join('RAG', pdf_file.filename)
            pdf_file.save(temp_path)

        #make dictionary from data from frontend
        input_dict = {
            "mode": data.get('mode'),
            "subject": data.get('subject'),
            "grade": data.get('grade'),
            "difficulty": data.get('difficulty'),
            "paper_format": data.get('format'),
            "fm": int(data.get('fm', 0)),
            "pm": int(data.get('pm', 0)),
            "topics": json.loads(data.get('topics', '[]')),
            "export_formats": json.loads(data.get('export_formats', '[]')),
            "mcqs": int(data.get('mcq', 0)),
            "vsqs": int(data.get('vsq', 0)),
            "sqs": int(data.get('sq', 0)),
            "lq": int(data.get('lq', 0))
        }

        paper_format = str(input_dict['paper_format']).strip()

        #json schemas for the LLM to follow
        json_schema_science = {
            "questions": [
                {
                    "type": "MCQ", 
                    "question": "Question text here?", 
                    "options": ["A", "B", "C", "D"], 
                    "answer": "A", 
                    "marks": 1
                },
                {
                    "type": "VSQ", 
                    "question": "Question text here?", 
                    "answer": "Short answer", 
                    "marks": 1
                },
                {
                    "type": "SQ", 
                    "question": "Question text here?", 
                    "answer": "answer answer of given question", 
                    "marks": 2
                },
                {
                    "type": "LQ", 
                    "question": "Question text here?", 
                    "answer": "answer of given question", 
                    "marks": 4
                }
            ]
        }
        json_schema_social = {
            "questions": [
                {
                    "type": "समूह (क) — धेरै छोटो उत्तर आउने प्रश्नहरू", 
                    "question": "प्रश्न यहाँ लेख्नुहोस्", 
                    "answer": "छोटो उत्तर",
                    "marks": 1
                },
                {
                    "type": "समूह (ख) — छोटो उत्तर आउने प्रश्नहरू", 
                    "question": "प्रश्न यहाँ लेख्नुहोस्", 
                    "answer": "दिइएको प्रश्नको उत्तर",
                    "marks": 3
                },
                {
                    "type": "खण्ड (ग) — लामो उत्तर आउने प्रश्नहरू", 
                    "question": "प्रश्न यहाँ लेख्नुहोस्", 
                    "answer": "दिइएको प्रश्नको उत्तर",
                    "marks": 5
                }
            ]
        }

        #getting prompt
        if "CDC" in paper_format:
            # Fixed CDC structure as per your original logic
            if "science" == input_dict['subject']:
                input_dict.update({"mcqs": 10, "vsqs": 8, "sqs": 8, "lq": 4})
                prompt = create_prompt_CDC_science_678(input_dict, json_schema_science)
            elif "samajik" == input_dict['subject']:
                input_dict.update({"mcqs": 0, "vsqs": 9, "sqs": 7, "lq": 4})
                prompt = social_prompt_68(input_dict, json_schema_social)
        elif "Custom" in paper_format:
            prompt = custom_prompt(input_dict)
        else:
            return jsonify({"success": False, "error": "Invalid format"}), 400

        # Call the LLM with the context file if it exists
        if "CDC" in paper_format:
            if input_dict['subject'] == "science":
                fdata = call_groq(prompt, pdfpath_science, pdf_text_book)
            if input_dict['subject'] == "samajik":
                fdata = call_groq(prompt, pdfpath_soc, pdf_text_book)
        elif "Custom" in paper_format:
            fdata = custom_qp(prompt)
        else:
            return jsonify({"success": False, "error": "Invalid format"}), 400
        
        #ading the filename
        base_filename = create_file_name(input_dict)
        
        # --- Export Logic ---
        if input_dict['mode'] == 'key':
            filename = f"{base_filename}_Answer_Key.pdf"
            save_path = os.path.join('static', filename)
            create_pdf_for_answer_key(fdata, save_path)
            return jsonify({"success": True, "file_url": f"/static/{filename}"})

        save_path_base = os.path.join('static', base_filename)
        formats = input_dict['export_formats']
        pdf_url = f"/static/{base_filename}.pdf"
        docx_url = f"/static/{base_filename}.docx"

        if "pdf" in formats:
            if "CDC" in paper_format:
                if input_dict['subject'] == "samajik":
                    # Using your specific social PDF function
                    create_social_pdf(fdata, base_filename)
                elif input_dict['subject'] == "science":
                    # Using the standard science/general PDF function
                    create_pdf(fdata, save_path_base, input_dict, 
                            os.getenv('path'), os.getenv('font_env', '12'))
            elif "Custom" in paper_format:
                create_custom(fdata, save_path_base, input_dict)

        # 2. Generate DOCX if requested
        if "docx" in formats:
            if input_dict['subject'] == "science":
                create_docx(fdata, save_path_base, input_dict, 
                            os.getenv('font'), os.getenv('font_env', '12'))
            elif input_dict['subject'] == "samajik":
                create_docx_social(fdata, save_path_base, input_dict, os.getenv('font_env', '12'))

        # 3. Determine which URL to return in the JSON response
        # If both exist, PDF is usually the preferred preview/download link
        if "pdf" in formats:
            return jsonify({"success": True, "file_url": pdf_url})
        else:
            return jsonify({"success": True, "file_url": docx_url})

    except Exception as e:
        print(f"Error: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
