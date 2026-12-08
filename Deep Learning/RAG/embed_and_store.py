def embed_and_store(chunks,embed_model,collection):
    embeddings=embed_model.encode(chunks).tolist()
    ids=[str(i) for i in range(len(chunks))]
    collection.add(documents=chunks,embeddings=embeddings,ids=ids)