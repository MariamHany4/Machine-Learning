import google.generativeai as genai
def ask(query,embed_model,collection,llm,topk=3,LLM_TEMP=0.3):
    query_embeddings=embed_model.encode([query]).tolist()
    results=collection.query(query_embeddings=query_embeddings,n_results=topk)
    retrieved_context="\n---\n".join(results["documents"][0])
    prompt=f"""
    You are an AI Assitant for the ByLaw at Faculty of Engineering, Ain Shams University. Your name is ASU-BOT.
    Your goal is to answer the users' questions in an easy and understandable manner.
    If information is not included in the context, then state that you don't have the relevant information to answer such question.
    Retrieved_context:{retrieved_context}
    User question: {query}
    """
    response=llm.generate_content(prompt,generation_config=genai.types.GenerationConfig(temperature=LLM_TEMP))
    print("User Question:", query)
    print("Response:", response.text)

    return response.text