import re
import math
from collections import Counter
from typing import List, Dict, Any, Tuple

class SimpleVectorSearch:
    """
    High-performance, pure-Python TF-IDF vector search and cosine similarity engine.
    Runs with zero external C-dependencies while delivering sub-millisecond legal search.
    """
    
    def __init__(self):
        self.documents: List[Dict[str, Any]] = []
        self.vocab: Dict[str, int] = {}
        self.idf: Dict[str, float] = {}
        self.doc_vectors: List[Dict[str, float]] = []
        
    def _tokenize(self, text: str) -> List[str]:
        # Lowercase and extract alphanumeric terms, removing short stopwords
        tokens = re.findall(r'\b[a-zA-Z0-9_\-]{3,}\b', text.lower())
        stopwords = {
            "the", "and", "for", "with", "that", "this", "from", "are", "which",
            "have", "has", "shall", "under", "such", "any", "all", "been", "was",
            "were", "will", "would", "could", "should", "their", "there", "about"
        }
        return [t for t in tokens if t not in stopwords]

    def fit_and_index(self, documents: List[Dict[str, Any]], text_fields: List[str] = None):
        """Index a list of documents by computing TF-IDF vectors."""
        self.documents = documents
        if text_fields is None:
            text_fields = ["title", "summary", "keywords", "code_reference", "analysis_guidance"]
            
        doc_tokens_list = []
        df_counter = Counter()
        
        for doc in documents:
            combined_text = " ".join([
                " ".join(doc[f]) if isinstance(doc.get(f), list) else str(doc.get(f, ""))
                for f in text_fields
            ])
            tokens = self._tokenize(combined_text)
            doc_tokens_list.append(tokens)
            unique_tokens = set(tokens)
            df_counter.update(unique_tokens)
            
        n_docs = len(documents)
        if n_docs == 0:
            return
            
        # Compute IDF
        self.idf = {
            term: math.log((n_docs + 1) / (df + 1)) + 1.0
            for term, df in df_counter.items()
        }
        
        # Compute doc TF-IDF vectors
        self.doc_vectors = []
        for tokens in doc_tokens_list:
            tf = Counter(tokens)
            total = len(tokens) or 1
            vec = {}
            for term, count in tf.items():
                if term in self.idf:
                    vec[term] = (count / total) * self.idf[term]
            # Normalize vector (L2 norm)
            norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
            norm_vec = {t: v / norm for t, v in vec.items()}
            self.doc_vectors.append(norm_vec)

    def search(self, query: str, top_k: int = 4) -> List[Tuple[Dict[str, Any], float]]:
        """Compute cosine similarity between query vector and indexed document vectors."""
        if not self.doc_vectors:
            return []
            
        q_tokens = self._tokenize(query)
        if not q_tokens:
            return []
            
        q_tf = Counter(q_tokens)
        q_total = len(q_tokens)
        q_vec = {}
        for term, count in q_tf.items():
            if term in self.idf:
                q_vec[term] = (count / q_total) * self.idf[term]
                
        q_norm = math.sqrt(sum(v * v for v in q_vec.values())) or 1.0
        q_norm_vec = {t: v / q_norm for t, v in q_vec.items()}
        
        scores = []
        for idx, doc_vec in enumerate(self.doc_vectors):
            dot_product = sum(doc_vec[term] * q_norm_vec[term] for term in q_norm_vec if term in doc_vec)
            scores.append((self.documents[idx], round(float(dot_product), 4)))
            
        scores.sort(key=lambda x: x[1], reverse=True)
        return scores[:top_k]
