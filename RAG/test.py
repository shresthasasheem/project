import json
import requests
from fpdf import FPDF
from io import BytesIO

# 1. Simulate the JSON output you'd get from Groq
groq_json_output = """
{
    "subject": "Biology",
    "topic": "Canine Anatomy",
    "questions": [
        {
            "id": 1,
            "text": "Identify the primary characteristics of the Golden Retriever breed.",
            "image_keyword": "golden-retriever"
        }
    ]
}
"""

def generate_dog_exam(json_data):
    data = json.loads(json_data)
    
    # Initialize FPDF2
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("helvetica", "B", 16)
    
    # Title
    pdf.cell(0, 10, f"{data['subject']} Exam: {data['topic']}", ln=True, align='C')
    pdf.ln(10)
    
    pdf.set_font("helvetica", size=12)
    
    for q in data['questions']:
        # Write the question text
        pdf.multi_cell(0, 10, f"Q1. {q['text']}")
        pdf.ln(5)
        
        # 2. Fetch the image based on the keyword
        print(f"Fetching image for: {q['image_keyword']}...")
        img_url = f"https://api.dicebear.com/7.x/avataaars/svg?seed={q['image_keyword']}" 
        # Note: For real photos, use: f"https://loremflickr.com/300/200/{q['image_keyword']}"
        
        try:
            img_res = requests.get(f"https://loremflickr.com/300/200/{q['image_keyword']}")
            if img_res.status_code == 200:
                img_bytes = BytesIO(img_res.content)
                
                # 3. Add image to PDF (x, y, width)
                # We place it below the question
                pdf.image(img_bytes, w=80) 
        except Exception as e:
            print(f"Could not load image: {e}")
            
    # Save the file
    pdf.output("VedaSetu_Dog_Test.pdf")
    print("Success! PDF generated: VedaSetu_Dog_Test.pdf")

# Run the function
generate_dog_exam(groq_json_output)