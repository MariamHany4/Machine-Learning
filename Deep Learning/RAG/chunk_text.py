def chunking_text(text,chunksize,chunkoverlap):
    if chunksize <= 0 or chunkoverlap < 0 or chunkoverlap >= chunksize:
        raise ValueError("Invalid chunk size or overlap")
    chunks=[]
    start=0
    while start <len(text):
        end=start+chunksize
        chunks.append(text[start:end])
        start+=chunksize-chunkoverlap
    return chunks