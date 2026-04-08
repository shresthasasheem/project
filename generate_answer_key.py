from groq import Groq
import json

def generate_key(content, api):

    """
    Call the Groq LLM to generate a detailed answer key for a given question paper.
 
    Args:
        content : The question paper content (string) to base the answer key on.
        api     : Groq API key string.
 
    Returns:
        Parsed JSON answer key as a Python object.
    """

    client = Groq(api_key=api)

    #prompt
    prompt = f""""Act as an expert educator. Based on the provided {content}, generate a comprehensive answer key.

    Format: Organize it clearly by section (e.g., Multiple Choice, Short Answer).

    Detail: For complex questions, provide a brief 'rationale' or explanation for the correct answer.

    Precision: Ensure all terminology matches the source text exactly."""

    #reponse
    response = client.chat.completions.create(
    model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": 
                "You are a helpful assistant. Provide the requested content directly. "
                "Do not include introductory remarks or conversational filler. "
                "Just provide the numbered questions and options."},
            {"role": "user", "content": prompt}
        ]
    )
    return json.loads(response.choices[0].message.content)