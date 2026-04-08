def call_groq(prompt):
    def load_pdf(file_path):
        text_data = []
        with open(file_path, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                content = page.extract_text()
                if content:
                    text_data.append(content)
        full_text = " ".join(text_data)
        return chunk_text(full_text)

    def chunk_text(text, chunk_size=500, overlap=50):
        words = text.split()
        chunks = []
        for i in range(0, len(words), chunk_size - overlap):
            chunk = " ".join(words[i:i + chunk_size])
            if len(chunk) > 50:
                chunks.append(chunk)
        return chunks

    # --- Embed ---
    embed_model = TextEmbedding("BAAI/bge-small-en-v1.5")  # ~50MB, downloads once

    def get_embeddings(texts):
        embeddings = list(embed_model.embed(texts))
        return np.array(embeddings).astype('float32')

    def build_index(documents):
        embeddings = get_embeddings(documents)
        faiss.normalize_L2(embeddings)
        index = faiss.IndexFlatIP(embeddings.shape[1])
        index.add(embeddings)
        return index, embeddings

    # --- Retrieve ---
    def retrieve(query, documents, index, k=3):
        q_vec = get_embeddings([query])
        faiss.normalize_L2(q_vec)
        _, indices = index.search(q_vec, k)
        return "\n\n---\n\n".join([documents[i] for i in indices[0]])

    # --- Generate ---
    def generate(query, context):
        response_format={"type": "json_object"}
        prompt = f"Context:\n{context}\n\nQuestion: {query}\n\nAnswer based only on the context above."
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "Answer using only the provided context. If unsure, say so."},
                {"role": "user", "content": prompt}
            ]
        )
        return response.choices[0].message.content

    # --- Run ---
    documents = load_pdf('RAG/question_paper_for_science_8_2026-02-22 19:04:44.679764.pdf')
    index, _ = build_index(documents)
    query = "generate me a science question paper for grade 5"
    context = retrieve(query, documents, index)
    content = generate(query, context)
    return json.loads(content)