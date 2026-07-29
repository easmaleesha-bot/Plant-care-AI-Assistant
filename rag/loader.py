import os
import glob

class DocumentChunk:
    def __init__(self, content: str, source: str, chunk_id: int):
        self.content = content
        self.source = source
        self.chunk_id = chunk_id

    def __repr__(self):
        return f"<DocumentChunk source={self.source} id={self.chunk_id}>"

def load_corpus_documents(corpus_dir: str = "data/corpus", chunk_size: int = 400, overlap: int = 50):
    """
    Loads all markdown and text files from the corpus directory and splits them
    into overlapping chunks with source metadata.
    """
    chunks = []
    
    # Collect files from corpus directory and root data directory
    file_paths = glob.glob(os.path.join(corpus_dir, "*.md")) + glob.glob(os.path.join(corpus_dir, "*.txt"))
    if not file_paths and os.path.exists("data/plant_knowledge.txt"):
        file_paths.append("data/plant_knowledge.txt")
        
    for file_path in file_paths:
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                text = f.read()
                
            source_name = os.path.basename(file_path)
            
            # Simple recursive chunking strategy
            words = text.split()
            step = chunk_size - overlap
            if step <= 0:
                step = chunk_size
                
            chunk_idx = 0
            for i in range(0, len(words), step):
                chunk_words = words[i:i + chunk_size]
                chunk_text = " ".join(chunk_words).strip()
                if len(chunk_text) > 20:
                    chunks.append(DocumentChunk(content=chunk_text, source=source_name, chunk_id=chunk_idx))
                    chunk_idx += 1
        except Exception as e:
            print(f"Error loading {file_path}: {e}")
            
    return chunks