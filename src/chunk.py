"""
Temporal Chunking Module
=========================
Chunks novel text while preserving temporal ordering.
Each chunk is tagged with position_ratio for narrative-phase reasoning.

Key Insight: Early, middle, and late story chunks may provide different
              types of evidence about character consistency.
"""

from typing import List, Dict, Any
import tiktoken
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TemporalChunk:
    """
    Represents a chunk of text with temporal metadata.
    """
    def __init__(self, text: str, chunk_id: int, position_ratio: float, 
                 start_char: int, end_char: int):
        self.text = text
        self.chunk_id = chunk_id
        self.position_ratio = position_ratio  # 0.0 to 1.0
        self.start_char = start_char
        self.end_char = end_char
        self.phase = self._determine_phase()
    
    def _determine_phase(self) -> str:
        """Classify chunk into narrative phase."""
        if self.position_ratio < 0.33:
            return "early"
        elif self.position_ratio < 0.67:
            return "mid"
        else:
            return "late"
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary representation."""
        return {
            'chunk_id': self.chunk_id,
            'text': self.text,
            'position_ratio': self.position_ratio,
            'phase': self.phase,
            'start_char': self.start_char,
            'end_char': self.end_char,
            'char_length': len(self.text),
            'word_count': len(self.text.split())
        }


class TemporalChunker:
    """
    Chunks novel text with strict temporal ordering preservation.
    
    Design Principles:
    - Chunks are 800-1200 tokens for embedding model efficiency
    - Overlap prevents context loss at boundaries
    - position_ratio enables temporal reasoning
    """
    
    def __init__(self, 
                 target_tokens: int = 1000,
                 overlap_tokens: int = 100,
                 encoding_name: str = "cl100k_base"):
        """
        Initialize chunker.
        
        Args:
            target_tokens: Target chunk size in tokens
            overlap_tokens: Overlap between chunks
            encoding_name: Tiktoken encoding to use
        """
        self.target_tokens = target_tokens
        self.overlap_tokens = overlap_tokens
        self.encoding = tiktoken.get_encoding(encoding_name)
        
        logger.info(f"Initialized TemporalChunker: {target_tokens} tokens/chunk, "
                   f"{overlap_tokens} token overlap")
    
    def chunk_novel(self, full_text: str) -> List[TemporalChunk]:
        """
        Chunk novel text with temporal metadata.
        
        Args:
            full_text: Complete novel text
            
        Returns:
            List of TemporalChunk objects in temporal order
        """
        logger.info(f"Chunking novel ({len(full_text):,} characters)...")
        
        # Encode entire text
        tokens = self.encoding.encode(full_text)
        total_tokens = len(tokens)
        
        logger.info(f"Total tokens in novel: {total_tokens:,}")
        
        chunks = []
        chunk_id = 0
        start_token_idx = 0
        
        while start_token_idx < total_tokens:
            # Determine chunk token range
            end_token_idx = min(start_token_idx + self.target_tokens, total_tokens)
            
            # Extract chunk tokens
            chunk_tokens = tokens[start_token_idx:end_token_idx]
            
            # Decode back to text
            chunk_text = self.encoding.decode(chunk_tokens)
            
            # Calculate character positions (approximate)
            # We need to find actual character positions in original text
            start_char = self._find_char_position(full_text, chunk_text, start_token_idx, tokens)
            end_char = start_char + len(chunk_text)
            
            # Calculate position ratio (0.0 = start, 1.0 = end)
            position_ratio = start_char / len(full_text)
            
            # Create chunk object
            chunk = TemporalChunk(
                text=chunk_text,
                chunk_id=chunk_id,
                position_ratio=position_ratio,
                start_char=start_char,
                end_char=end_char
            )
            
            chunks.append(chunk)
            
            # Move to next chunk (with overlap)
            start_token_idx += (self.target_tokens - self.overlap_tokens)
            chunk_id += 1
        
        logger.info(f"Created {len(chunks)} chunks")
        logger.info(f"Phase distribution: "
                   f"early={sum(1 for c in chunks if c.phase == 'early')}, "
                   f"mid={sum(1 for c in chunks if c.phase == 'mid')}, "
                   f"late={sum(1 for c in chunks if c.phase == 'late')}")
        
        return chunks
    
    def _find_char_position(self, full_text: str, chunk_text: str, 
                           token_idx: int, all_tokens: List[int]) -> int:
        """
        Find approximate character position of chunk in full text.
        
        This is an approximation based on token-to-character ratio.
        """
        # Calculate approximate character position
        total_tokens = len(all_tokens)
        total_chars = len(full_text)
        
        # Linear approximation
        approx_char_pos = int((token_idx / total_tokens) * total_chars)
        
        # Try to find actual occurrence (with some search window)
        search_start = max(0, approx_char_pos - 500)
        search_end = min(len(full_text), approx_char_pos + 500)
        
        # Search for chunk text in vicinity
        search_window = full_text[search_start:search_end]
        
        # Try first 100 chars of chunk for matching
        chunk_prefix = chunk_text[:min(100, len(chunk_text))]
        
        if chunk_prefix in search_window:
            relative_pos = search_window.index(chunk_prefix)
            return search_start + relative_pos
        
        # Fallback to approximation
        return approx_char_pos


def chunk_text_with_temporal_metadata(full_text: str, 
                                      target_tokens: int = 1000,
                                      overlap_tokens: int = 100) -> List[Dict[str, Any]]:
    """
    Convenience function to chunk text and return dictionaries.
    
    Args:
        full_text: Complete text to chunk
        target_tokens: Target tokens per chunk
        overlap_tokens: Overlap between chunks
        
    Returns:
        List of chunk dictionaries
    """
    chunker = TemporalChunker(target_tokens=target_tokens, 
                              overlap_tokens=overlap_tokens)
    chunks = chunker.chunk_novel(full_text)
    
    return [chunk.to_dict() for chunk in chunks]


if __name__ == "__main__":
    # Test chunking
    sample_text = """
    This is a sample novel text that we'll use for testing.
    In the beginning, our protagonist was young and naive.
    As time passed, they learned valuable lessons.
    By the end of the story, they had transformed completely.
    """ * 100  # Repeat to make it longer
    
    chunks = chunk_text_with_temporal_metadata(sample_text, 
                                               target_tokens=200,
                                               overlap_tokens=20)
    
    print(f"\nCreated {len(chunks)} chunks:")
    for i, chunk in enumerate(chunks[:3]):  # Show first 3
        print(f"\nChunk {i}:")
        print(f"  Position ratio: {chunk['position_ratio']:.3f}")
        print(f"  Phase: {chunk['phase']}")
        print(f"  Words: {chunk['word_count']}")
