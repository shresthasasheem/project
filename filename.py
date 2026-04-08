from datetime import datetime

time = datetime.now()

def create_file_name(inputs):
    file_name = f"question_paper_for_{inputs['subject']}_{inputs['grade']}_{str(time)}"
    return file_name