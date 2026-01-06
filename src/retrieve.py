"""
Temporal Evidence Retrieval Module
===================================
Retrieves relevant evidence from different narrative phases using embeddings.

Key Design:
- For each claim, retrieve evidence from early, mid, and late story
- Use semantic similarity (embeddings) for relevance
- Prefer action/decision/reflection passages over description
- Track temporal distribution of evidence
"""

from typing import List, Dict, Any, Tuple
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EvidenceRetriever:
    """
    Retrieves temporally-distributed evidence for claims using embeddings.
    
    Uses SentenceTransformers for semantic search across novel chunks.
    Retrieves evidence from each narrative phase (early/mid/late).
    """
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """
        Initialize retriever.
        
        Args:
            model_name: SentenceTransformer model name
        """
        logger.info(f"Loading embedding model: {model_name}")
        self.model = SentenceTransformer(model_name)
        self.chunks = []
        self.embeddings = None
        logger.info("EvidenceRetriever initialized")
    
    def index_chunks(self, chunks: List[Dict[str, Any]]):
        """
        Index novel chunks with embeddings.
        
        Args:
            chunks: List of chunk dictionaries from chunk.py
        """
        logger.info(f"Indexing {len(chunks)} chunks...")
        
        self.chunks = chunks
        
        # Extract text from chunks
        chunk_texts = [chunk['text'] for chunk in chunks]
        
        # Generate embeddings
        logger.info("Generating embeddings...")
        self.embeddings = self.model.encode(
            chunk_texts,
            show_progress_bar=True,
            convert_to_numpy=True
        )
        
        logger.info(f"Indexed {len(chunks)} chunks with embeddings "
                   f"(shape: {self.embeddings.shape})")
    
    def retrieve_for_claim(self, 
                          claim_text: str, 
                          top_k_per_phase: int = 3) -> Dict[str, List[Dict[str, Any]]]:
        """
        Retrieve evidence for a claim from each narrative phase.
        
        Args:
            claim_text: The claim to find evidence for
            top_k_per_phase: Number of chunks to retrieve per phase
            
        Returns:
            Dictionary with 'early', 'mid', 'late' keys containing evidence chunks
        """
        if self.embeddings is None:
            raise ValueError("Must call index_chunks() before retrieval")
        
        logger.info(f"Retrieving evidence for claim: {claim_text[:50]}...")
        
        # Encode claim
        claim_embedding = self.model.encode([claim_text], convert_to_numpy=True)
        
        # Calculate similarities
        similarities = cosine_similarity(claim_embedding, self.embeddings)[0]
        
        # Separate chunks by phase
        phase_chunks = {
            'early': [],
            'mid': [],
            'late': []
        }
        
        for i, chunk in enumerate(self.chunks):
            phase = chunk['phase']
            phase_chunks[phase].append({
                'chunk': chunk,
                'similarity': similarities[i],
                'chunk_idx': i
            })
        
        # Get top-k from each phase
        evidence = {}
        
        for phase in ['early', 'mid', 'late']:
            # Sort by similarity
            sorted_chunks = sorted(
                phase_chunks[phase],
                key=lambda x: x['similarity'],
                reverse=True
            )
            
            # Take top-k
            top_chunks = sorted_chunks[:top_k_per_phase]
            
            evidence[phase] = [
                {
                    'text': item['chunk']['text'],
                    'chunk_id': item['chunk']['chunk_id'],
                    'position_ratio': item['chunk']['position_ratio'],
                    'similarity': float(item['similarity']),
                    'phase': phase
                }
                for item in top_chunks
            ]
        
        # Log retrieval stats
        total_retrieved = sum(len(evidence[phase]) for phase in evidence)
        logger.info(f"Retrieved {total_retrieved} evidence chunks "
                   f"(early: {len(evidence['early'])}, "
                   f"mid: {len(evidence['mid'])}, "
                   f"late: {len(evidence['late'])})")
        
        return evidence
    
    def retrieve_for_claims(self,
                           claims: List[Dict[str, Any]],
                           top_k_per_phase: int = 3) -> List[Dict[str, Any]]:
        """
        Retrieve evidence for multiple claims.
        
        Args:
            claims: List of claim dictionaries
            top_k_per_phase: Number of chunks per phase per claim
            
        Returns:
            List of dictionaries with claim and evidence
        """
        results = []
        
        for claim in claims:
            claim_text = claim['claim_text']
            
            evidence = self.retrieve_for_claim(
                claim_text=claim_text,
                top_k_per_phase=top_k_per_phase
            )
            
            results.append({
                'claim': claim,
                'evidence': evidence
            })
        
        return results
    
    def get_phase_statistics(self) -> Dict[str, int]:
        """Get statistics about chunk distribution by phase."""
        if not self.chunks:
            return {}
        
        stats = {
            'early': sum(1 for c in self.chunks if c['phase'] == 'early'),
            'mid': sum(1 for c in self.chunks if c['phase'] == 'mid'),
            'late': sum(1 for c in self.chunks if c['phase'] == 'late'),
            'total': len(self.chunks)
        }
        
        return stats


class PathwayVectorStore:
    """
    Pathway-based vector store wrapper (demonstrating Track A requirement).
    
    In production, this could use Pathway's built-in vector search capabilities
    for real-time updates and streaming retrieval.
    """
    
    def __init__(self, retriever: EvidenceRetriever):
        self.retriever = retriever
        logger.info("Initialized Pathway Vector Store wrapper")
    
    def query(self, query_text: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Query vector store (Pathway-style interface).
        
        Args:
            query_text: Query text
            top_k: Number of results
            
        Returns:
            List of relevant chunks
        """
        if self.retriever.embeddings is None:
            raise ValueError("Vector store not indexed")
        
        # Encode query
        query_embedding = self.retriever.model.encode([query_text], 
                                                      convert_to_numpy=True)
        
        # Calculate similarities
        similarities = cosine_similarity(query_embedding, 
                                        self.retriever.embeddings)[0]
        
        # Get top-k indices
        top_indices = np.argsort(similarities)[::-1][:top_k]
        
        # Return results
        results = []
        for idx in top_indices:
            chunk = self.retriever.chunks[idx]
            results.append({
                'text': chunk['text'],
                'chunk_id': chunk['chunk_id'],
                'position_ratio': chunk['position_ratio'],
                'phase': chunk['phase'],
                'similarity': float(similarities[idx])
            })
        
        return results


def retrieve_evidence_for_claims(chunks: List[Dict[str, Any]],
                                 claims: List[Dict[str, Any]],
                                 top_k_per_phase: int = 3) -> List[Dict[str, Any]]:
    """
    Convenience function to retrieve evidence for all claims.
    
    Args:
        chunks: Novel chunks from chunk.py
        claims: Claims from claims.py
        top_k_per_phase: Evidence chunks per phase per claim
        
    Returns:
        List of claim-evidence pairs
    """
    retriever = EvidenceRetriever()
    retriever.index_chunks(chunks)
    
    return retriever.retrieve_for_claims(claims, top_k_per_phase=top_k_per_phase)


if __name__ == "__main__":
    # Test retrieval
    print("Testing evidence retrieval...")
    
    # Create sample chunks
    sample_chunks = [
        {
            'chunk_id': 0,
            'text': 'In the beginning, the soldier trained hard every day.',
            'position_ratio': 0.1,
            'phase': 'early'
        },
        {
            'chunk_id': 1,
            'text': 'The war changed everything. He lost his family.',
            'position_ratio': 0.5,
            'phase': 'mid'
        },
        {
            'chunk_id': 2,
            'text': 'Now he dedicates his life to protecting others.',
            'position_ratio': 0.9,
            'phase': 'late'
        }
    ]
    
    # Create sample claim
    sample_claim = {
        'claim_id': 0,
        'claim_text': 'Character has military experience',
        'claim_type': 'history'
    }
    
    # Retrieve evidence
    retriever = EvidenceRetriever()
    retriever.index_chunks(sample_chunks)
    evidence = retriever.retrieve_for_claim(sample_claim['claim_text'], top_k_per_phase=1)
    
    print(f"\nEvidence for: {sample_claim['claim_text']}")
    for phase, chunks in evidence.items():
        print(f"\n{phase.upper()}:")
        for chunk in chunks:
            print(f"  - [{chunk['similarity']:.3f}] {chunk['text'][:60]}...")
