import json

def create_prompt_CDC_science_678(input_dict, json_schema):
    
    #yesterday the prompt file suddenly disspeared so i had to change it.
    if not isinstance(input_dict, dict):
        return "Error: Input must be a dictionary"

    # Join topics into a string if they are a list
    topics_str = ", ".join(input_dict.get('topics', [])) if isinstance(input_dict.get('topics'), list) else input_dict.get('topics', 'All Topics')
    prompt = f"""
   Role: "Act as a Senior Science Curriculum Expert for the CDC (Curriculum Development Centre) Nepal. Your task is to design a high-quality, case-based summative assessment for Class {input_dict['grade']} students."

    Task: "Generate a {input_dict['difficulty']} Science and Technology question paper based on the 2078 BS Specification Grid, in english language. Total Marks: 50. Total Time: 2 Hours."
    Constraint 1: Question Type & Cognitive Level Distribution

    The paper must follow this exact structure:

        10 MCQs (1 mark each): 2 Knowledge, 3 Comprehension, 3 Application, 2 Higher Ability.

        8 Very Short Questions (1 mark each): 2 Knowledge, 2 Comprehension, 2 Application, 2 Higher Ability.

        8 Short Questions (2 marks each): 1 Knowledge, 3 Comprehension, 3 Application, 1 Higher Ability.

        4 Long Questions (4 marks each): 1 Knowledge, 1 Comprehension, 1 Application, 1 Higher Ability. Format these as multi-part questions (e.g., 2+2 or 1+3)."

    Constraint 2: Unit-Wise Weightage

    Ensure that only {topics_str} are there

        Section A (MCQs): 10 Questions. 10% Context. Keep these direct and factual to test core memory.
        Section B (Very Short): 8 Questions. 25% Context. Only 2 questions should be scenario-based; the rest should be one-sentence definitions.
        Section C (Short): 8 Questions. 75% Context. 6 out of 8 questions should start with a small observation or "Why" scenario (e.g., 'Why do we feel a jerk when a bus stops?').
        Section D (Long): 4 Questions. 80% Context. each question should have 2 sub questions such that the total marks for each question becomes 4. each question must be delimited by a new line.
        Nepali Context: Use local names (e.g., Ram, Dolma), local geography (e.g., Terai heat, Himalayan altitude).
        Higher Ability: Must ask for a comparison, evaluation, or design of an experiment.

    "You are an exam generator. Use ONLY the provided context to create questions. Output ONLY valid JSON."

    Output Format:

    "Present the question paper clearly labeled by section in a professional way."
    OUTPUT RULES:
    1. Return ONLY a valid JSON object.
    2. STRICT SYNTAX: Use only double quotes (") for keys and string values.
    3. NO EXPLANATIONS: Do not include any text before or after the JSON.
    4. SCHEMA ADHERENCE: Ensure the "options" field is a standard JSON list of strings: ["Option 1", "Option 2", "Option 3", "Option 4"].
    5. Do NOT use "=" or "(" to define properties. Follow this exact format: "key": "value".
    You MUST return a JSON object with a "questions" list.
    Return ONLY the JSON. Structure: {json.dumps(json_schema)}
    """
    return prompt

def custom_prompt(input_dict):
    return f"""
    Role: Expert Educator.
    Task: Generate a professional question paper for Grade {input_dict['grade']} {input_dict['subject']}.
    Topics: {input_dict['topics']}
    Difficulty: {input_dict['difficulty']}
    Constraint 1: Question Type & Cognitive Level Distribution

    The paper must follow this exact structure:

        You MUST return a JSON object with a root key 'questions' containing:
        - {input_dict.get('mcqs', 0)} MCQs (type: 'MCQ', include 'options' list) (1 mark each)
        - {input_dict.get('vsqs', 0)} Very Short Questions (type: 'VSQ') (1 mark each)
        - {input_dict.get('sqs', 0)} Short Questions (type: 'SQ') (2 mark each)
        - {input_dict.get('lq', 0)} Long Questions (type: 'LQ') (4 marks each) Format these as multi-part questions (e.g., 2+2 or 1+3).

    Constraint 2: Unit-Wise Weightage

        Section A (MCQs):10% Context. Keep these direct and factual to test core memory.
        Section B (Very Short):25% Context. atmost 2 questions should be scenario-based; the rest should be one-sentence definitions.
        Section C (Short):75% Context.
        Section D (Long):80% Context. All {input_dict.get('lq', 0)} questions must be high-quality case studies with sub-parts (1+1+2 or 1+3).
        Nepali Context: Use local names (e.g., Ram, Dolma), local geography (e.g., Terai heat, Himalayan altitude).
        Higher Ability: Must ask for a comparison, evaluation, or design of an experiment.

    Output Format:

    "Present the question paper clearly labeled by section in a professional way."
    You MUST return a JSON object with a root key 'questions'.

    Each object must have: 'type', 'question', 'marks', 'options' (if MCQ), and 'answer'.
    
    ### Guidelines:
    - Language: English.
    - Ensure questions vary in cognitive level (Recall to Analysis).
    """

def social_prompt_68(input_dict, json_schema):
    prompt = f"""
        Role: You are an expert Nepali social studies teacher and question paper setter for grades 6-8.

        Task: Generate a professional {input_dict['difficulty']} question paper for Grade {input_dict['grade']} 
        on the subject: सामाजिक अध्ययन तथा मानव मूल्य शिक्षा (Samajik Adhayan tatha Manav Mulya Shiksha).

        LANGUAGE REQUIREMENT: The entire question paper — all sections, labels, and questions — MUST be written in Nepali (Devanagari script).

        TOPICS TO COVER (questions must only be drawn from these topics):
        {input_dict['topics']}

        STRICT QUESTION FORMAT — follow exactly as per the specification grid (विशिष्टीकरण तालिका):

        समूह (क) — धेरै छोटो उत्तर आउने प्रश्नहरू  → 9 questions × 1 mark = 9 marks
        समूह (ख) — छोटो उत्तर आउने प्रश्नहरू       → 7 questions × 3 marks = 21 marks
        खण्ड (ग) — लामो उत्तर आउने प्रश्नहरू        → 4 questions × 5 marks = 20 marks
        जम्मा: 20 प्रश्न, पूर्णाङ्क: ५०

        COGNITIVE LEVEL DISTRIBUTION (follow approximately):
        - ज्ञान र बोध (Knowledge & Comprehension): 46%
        - प्रयोग र सिर्जनात्मक सिप (Application & Creative Skills): 28%
        - उच्च दक्षता (Higher Order Thinking — analysis, critical thinking, values & attitudes): 26%

        OUTPUT RULES:
        - Return ONLY a valid JSON object. No markdown, no explanation, no preamble.
        - Do NOT wrap in ```json``` code blocks.
        - All question text must be in Nepali (Devanagari script).
        - Section headers and labels must also be in Nepali.

        You MUST return a JSON object with a "questions" list.
        Return ONLY the JSON. Structure: {json.dumps(json_schema)}
    """

    return prompt