"""
Claim-Evidence Scoring Module
==============================
Evaluates compatibility between claims and evidence using LLM as judge.

Core Principle:
The LLM is used ONLY for structured evaluation, not generation.
It answers: "Does this evidence SUPPORT, CONTRADICT, or remain NEUTRAL 
            toward this claim?"

Output: SUPPORT / NEUTRAL / CONTRADICT for each claim-evidence pair.
"""

from typing import List, Dict, Any, Literal
import os
import google.generativeai as genai
import logging
from enum import Enum

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Verdict(str, Enum):
    """Possible verdicts for claim-evidence evaluation."""
    SUPPORT = "SUPPORT"
    NEUTRAL = "NEUTRAL"
    CONTRADICT = "CONTRADICT"


class EvidenceScore:
    """Represents evaluation of evidence for a claim."""
    
    def __init__(self, 
                 claim_id: int,
                 phase: str,
                 verdict: Verdict,
                 confidence: float,
                 reasoning: str):
        self.claim_id = claim_id
        self.phase = phase
        self.verdict = verdict
        self.confidence = confidence
        self.reasoning = reasoning
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'claim_id': self.claim_id,
            'phase': self.phase,
            'verdict': self.verdict.value,
            'confidence': self.confidence,
            'reasoning': self.reasoning
        }


class ClaimEvaluator:
    """
    Evaluates claims against evidence using LLM as structured judge.
    
    Design:
    - LLM evaluates each claim against evidence from each phase
    - Temporal consistency is tracked (early vs late contradictions)
    - Confidence scores weight the final decision
    """
    
    def __init__(self, model: str = "gemini-2.5-flash", api_key: str = None):
        """
        Initialize evaluator.
        
        Args:
            model: Gemini model to use
            api_key: Gemini API key
        """
        self.model = model
        api_key = api_key or os.getenv("GEMINI_API_KEY")
        genai.configure(api_key=api_key)
        self.client = genai.GenerativeModel(model)
        logger.info(f"Initialized ClaimEvaluator with model: {model}")
    
    def evaluate_claim_with_evidence(self,
                                    claim: Dict[str, Any],
                                    evidence: Dict[str, List[Dict[str, Any]]]) -> List[EvidenceScore]:
        """
        Evaluate a claim against evidence from all phases.
        
        Args:
            claim: Claim dictionary
            evidence: Evidence dictionary with 'early', 'mid', 'late' keys
            
        Returns:
            List of EvidenceScore objects (one per phase)
        """
        claim_text = claim['claim_text']
        logger.info(f"Evaluating claim {claim['claim_id']}: {claim_text[:50]}...")
        
        scores = []
        
        for phase in ['early', 'mid', 'late']:
            phase_evidence = evidence[phase]
            
            if not phase_evidence:
                # No evidence in this phase
                scores.append(EvidenceScore(
                    claim_id=claim['claim_id'],
                    phase=phase,
                    verdict=Verdict.NEUTRAL,
                    confidence=0.0,
                    reasoning="No evidence found in this phase"
                ))
                continue
            
            # Combine evidence chunks for this phase
            combined_evidence = "\n\n".join([
                f"[Passage {i+1}] {ev['text'][:500]}"  # Limit passage length
                for i, ev in enumerate(phase_evidence)
            ])
            
            # Evaluate
            verdict, confidence, reasoning = self._evaluate_single(
                claim_text=claim_text,
                evidence_text=combined_evidence,
                phase=phase
            )
            
            scores.append(EvidenceScore(
                claim_id=claim['claim_id'],
                phase=phase,
                verdict=verdict,
                confidence=confidence,
                reasoning=reasoning
            ))
        
        return scores
    
    def _evaluate_single(self, 
                        claim_text: str, 
                        evidence_text: str,
                        phase: str) -> tuple[Verdict, float, str]:
        """
        Evaluate claim against evidence using LLM.
        
        Returns:
            (verdict, confidence, reasoning)
        """
        prompt = self._build_evaluation_prompt(claim_text, evidence_text, phase)
        
        full_prompt = self._get_system_prompt() + "\n\n" + prompt
        
        response = self.client.generate_content(
            full_prompt,
            generation_config=genai.types.GenerationConfig(
                temperature=0.0,  # Deterministic
            )
        )
        
        # Parse response
        response_text = response.text
        verdict, confidence, reasoning = self._parse_evaluation(response_text)
        
        return verdict, confidence, reasoning
    
    def _get_system_prompt(self) -> str:
        return """You are an expert literary analyst evaluating character consistency.

Your task: Determine if evidence from a novel SUPPORTS, CONTRADICTS, or is NEUTRAL 
           toward a specific claim about a character's backstory.

SUPPORT: The evidence directly validates or is consistent with the claim.
CONTRADICT: The evidence makes the claim impossible or highly implausible.
NEUTRAL: The evidence neither supports nor contradicts the claim.

Be conservative: Only mark CONTRADICT if there's a clear logical impossibility.
Consider that characters can change over time."""
    
    def _build_evaluation_prompt(self, claim: str, evidence: str, phase: str) -> str:
        return f"""Evaluate this claim against evidence from the {phase} part of the story.

CLAIM:
{claim}

EVIDENCE FROM {phase.upper()} STORY:
{evidence}

Provide your evaluation in this exact format:

VERDICT: [SUPPORT / NEUTRAL / CONTRADICT]
CONFIDENCE: [0.0 to 1.0]
REASONING: [One sentence explaining your decision]

Example:
VERDICT: SUPPORT
CONFIDENCE: 0.8
REASONING: The passage shows the character demonstrating combat skills consistent with military training.

Now evaluate:"""
    
    def _parse_evaluation(self, response_text: str) -> tuple[Verdict, float, str]:
        """Parse LLM evaluation response."""
        lines = response_text.strip().split('\n')
        
        verdict = Verdict.NEUTRAL
        confidence = 0.5
        reasoning = "Unable to parse evaluation"
        
        for line in lines:
            line = line.strip()
            
            if line.startswith('VERDICT:'):
                verdict_text = line.split(':', 1)[1].strip().upper()
                try:
                    verdict = Verdict[verdict_text]
                except KeyError:
                    logger.warning(f"Unknown verdict: {verdict_text}")
            
            elif line.startswith('CONFIDENCE:'):
                conf_text = line.split(':', 1)[1].strip()
                try:
                    confidence = float(conf_text)
                except ValueError:
                    logger.warning(f"Invalid confidence: {conf_text}")
            
            elif line.startswith('REASONING:'):
                reasoning = line.split(':', 1)[1].strip()
        
        return verdict, confidence, reasoning
    
    def evaluate_all_claims(self,
                           claim_evidence_pairs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Evaluate all claims with their evidence.
        
        Args:
            claim_evidence_pairs: List of dicts with 'claim' and 'evidence' keys
            
        Returns:
            List of evaluation results
        """
        results = []
        
        for pair in claim_evidence_pairs:
            claim = pair['claim']
            evidence = pair['evidence']
            
            scores = self.evaluate_claim_with_evidence(claim, evidence)
            
            results.append({
                'claim': claim,
                'scores': [score.to_dict() for score in scores]
            })
        
        return results


def evaluate_claims(claim_evidence_pairs: List[Dict[str, Any]],
                   model: str = "gemini-2.5-flash") -> List[Dict[str, Any]]:
    """
    Convenience function to evaluate all claims.
    
    Args:
        claim_evidence_pairs: Output from retrieve.py
        model: Gemini model to use
        
    Returns:
        List of evaluation results
    """
    evaluator = ClaimEvaluator(model=model)
    return evaluator.evaluate_all_claims(claim_evidence_pairs)


if __name__ == "__main__":
    # Test evaluation
    sample_claim = {
        'claim_id': 0,
        'claim_text': 'Character has military training',
        'claim_type': 'skill'
    }
    
    sample_evidence = {
        'early': [{
            'text': 'He trained as a soldier from a young age.',
            'chunk_id': 0,
            'similarity': 0.9
        }],
        'mid': [{
            'text': 'In battle, his tactics showed years of experience.',
            'chunk_id': 5,
            'similarity': 0.85
        }],
        'late': [{
            'text': 'He never learned to fight properly.',
            'chunk_id': 10,
            'similarity': 0.7
        }]
    }
    
    try:
        evaluator = ClaimEvaluator()
        scores = evaluator.evaluate_claim_with_evidence(sample_claim, sample_evidence)
        
        print(f"\nEvaluation for: {sample_claim['claim_text']}")
        for score in scores:
            print(f"\n{score.phase.upper()}:")
            print(f"  Verdict: {score.verdict.value}")
            print(f"  Confidence: {score.confidence}")
            print(f"  Reasoning: {score.reasoning}")
    except Exception as e:
        print(f"\n⚠ Error: {e}")
        print("Make sure GEMINI_API_KEY is set")
