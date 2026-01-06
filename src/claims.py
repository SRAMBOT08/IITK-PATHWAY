"""
Backstory Claim Decomposition Module
=====================================
Converts proposed backstory into atomic, testable claims.

Core Reasoning:
- A backstory is a hypothesis about the character's past
- Each claim must be individually verifiable or falsifiable
- Claims represent beliefs, motivations, fears, commitments, skills

Example:
Backstory: "John was a soldier who lost his family in war"
Claims:
  1. John has military training/experience
  2. John experienced traumatic loss
  3. John's motivations stem from protecting others
  4. John has combat skills
  5. John may have PTSD or war-related trauma
"""

from typing import List, Dict, Any
import os
import google.generativeai as genai
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Claim:
    """Represents a single atomic claim from backstory."""
    
    def __init__(self, claim_id: int, claim_text: str, claim_type: str):
        self.claim_id = claim_id
        self.claim_text = claim_text
        self.claim_type = claim_type  # belief, motivation, skill, trait, history
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'claim_id': self.claim_id,
            'claim_text': self.claim_text,
            'claim_type': self.claim_type
        }


class BackstoryDecomposer:
    """
    Decomposes backstory into atomic claims using LLM.
    
    The LLM is used here for structured decomposition, not generation.
    This is a valid use case for the hackathon constraints.
    """
    
    def __init__(self, model: str = "gemini-2.5-flash", api_key: str = None):
        """
        Initialize decomposer.
        
        Args:
            model: Gemini model to use
            api_key: Gemini API key (or set GEMINI_API_KEY env var)
        """
        self.model = model
        api_key = api_key or os.getenv("GEMINI_API_KEY")
        genai.configure(api_key=api_key)
        self.client = genai.GenerativeModel(model)
        logger.info(f"Initialized BackstoryDecomposer with model: {model}")
    
    def decompose(self, backstory_text: str, num_claims: int = 8) -> List[Claim]:
        """
        Decompose backstory into atomic claims.
        
        Args:
            backstory_text: The proposed backstory
            num_claims: Target number of claims (5-8 recommended)
            
        Returns:
            List of Claim objects
        """
        logger.info(f"Decomposing backstory into ~{num_claims} atomic claims...")
        
        prompt = self._build_decomposition_prompt(backstory_text, num_claims)
        
        full_prompt = self._get_system_prompt() + "\n\n" + prompt
        
        response = self.client.generate_content(
            full_prompt,
            generation_config=genai.types.GenerationConfig(
                temperature=0.0,  # Deterministic
            )
        )
        
        # Parse response
        claims_text = response.text
        claims = self._parse_claims(claims_text)
        
        logger.info(f"Extracted {len(claims)} claims from backstory")
        
        return claims
    
    def _get_system_prompt(self) -> str:
        return """You are an expert at analyzing character backstories in novels.

Your task is to decompose a proposed character backstory into atomic, testable claims.

Each claim should:
1. Be specific and falsifiable
2. Represent a belief, motivation, skill, personality trait, or historical fact
3. Be independently verifiable from the novel
4. Be essential to the character's identity

Avoid vague or trivial claims."""
    
    def _build_decomposition_prompt(self, backstory: str, num_claims: int) -> str:
        return f"""Decompose this character backstory into {num_claims} atomic claims.

BACKSTORY:
{backstory}

For each claim, provide:
1. The claim text (one sentence)
2. The claim type (one of: belief, motivation, skill, trait, history)

Format your response as:

CLAIM 1 [type]: <claim text>
CLAIM 2 [type]: <claim text>
...

Example format:
CLAIM 1 [history]: Character served in the military
CLAIM 2 [skill]: Character has combat training
CLAIM 3 [trait]: Character is protective of others

Now decompose the above backstory:"""
    
    def _parse_claims(self, claims_text: str) -> List[Claim]:
        """Parse LLM response into Claim objects."""
        claims = []
        lines = claims_text.strip().split('\n')
        
        claim_id = 0
        for line in lines:
            line = line.strip()
            if not line or not line.startswith('CLAIM'):
                continue
            
            try:
                # Extract claim type and text
                # Format: CLAIM N [type]: text
                parts = line.split(':', 1)
                if len(parts) != 2:
                    continue
                
                header = parts[0]  # "CLAIM N [type]"
                claim_text = parts[1].strip()
                
                # Extract type from header
                type_start = header.find('[')
                type_end = header.find(']')
                
                if type_start != -1 and type_end != -1:
                    claim_type = header[type_start+1:type_end].strip()
                else:
                    claim_type = "unknown"
                
                claims.append(Claim(
                    claim_id=claim_id,
                    claim_text=claim_text,
                    claim_type=claim_type
                ))
                
                claim_id += 1
                
            except Exception as e:
                logger.warning(f"Failed to parse claim line: {line} ({e})")
                continue
        
        return claims


def decompose_backstory(backstory_text: str, 
                        num_claims: int = 8,
                        model: str = "gemini-2.5-flash") -> List[Dict[str, Any]]:
    """
    Convenience function to decompose backstory.
    
    Args:
        backstory_text: The backstory to decompose
        num_claims: Number of claims to extract
        model: Gemini model to use
        
    Returns:
        List of claim dictionaries
    """
    decomposer = BackstoryDecomposer(model=model)
    claims = decomposer.decompose(backstory_text, num_claims=num_claims)
    
    return [claim.to_dict() for claim in claims]


if __name__ == "__main__":
    # Test decomposition
    sample_backstory = """
    Sarah grew up in a small coastal town where her father was a fisherman.
    She lost her mother to illness when she was young, which made her fiercely
    independent and distrustful of forming deep connections. She learned to
    sail and navigate by the stars, spending most of her childhood on the water.
    This isolation shaped her into someone who values freedom above all else.
    """
    
    try:
        claims = decompose_backstory(sample_backstory, num_claims=6)
        
        print(f"\nExtracted {len(claims)} claims:")
        for claim in claims:
            print(f"\n  [{claim['claim_type']}] {claim['claim_text']}")
    except Exception as e:
        print(f"\n⚠ Error: {e}")
        print("Make sure GEMINI_API_KEY is set in environment")
