"""
Global Decision Module
======================
Makes final binary decision based on constraint satisfaction logic.

Decision Logic:
1. If ANY core claim has strong contradiction → REJECT (output 0)
2. If multiple claims have weak contradictions → REJECT (output 0)
3. Otherwise → ACCEPT (output 1)

This is constraint satisfaction, not voting or averaging.
A backstory must be globally consistent; a single impossibility falsifies it.
"""

from typing import List, Dict, Any
import logging
from enum import Enum

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Decision(str, Enum):
    """Binary decision outcomes."""
    CONSISTENT = "1"      # Backstory is consistent
    INCONSISTENT = "0"    # Backstory is inconsistent


class ConsistencyDecider:
    """
    Makes global consistency decision based on accumulated evidence.
    
    Philosophy:
    - We're testing for global impossibility, not local plausibility
    - A single strong contradiction can invalidate the entire backstory
    - Multiple weak contradictions accumulate to invalidation
    - Temporal contradictions (late story vs early claims) are weighted higher
    """
    
    def __init__(self,
                 strong_contradiction_threshold: float = 0.7,
                 weak_contradiction_count_threshold: int = 2):
        """
        Initialize decider.
        
        Args:
            strong_contradiction_threshold: Confidence threshold for strong contradiction
            weak_contradiction_count_threshold: Number of weak contradictions to reject
        """
        self.strong_threshold = strong_contradiction_threshold
        self.weak_threshold = weak_contradiction_count_threshold
        logger.info(f"Initialized ConsistencyDecider "
                   f"(strong_threshold={strong_contradiction_threshold}, "
                   f"weak_threshold={weak_contradiction_count_threshold})")
    
    def decide(self, evaluations: List[Dict[str, Any]]) -> tuple[Decision, Dict[str, Any]]:
        """
        Make global consistency decision.
        
        Args:
            evaluations: List of claim evaluations from score.py
            
        Returns:
            (decision, explanation_dict)
        """
        logger.info(f"Making global decision for {len(evaluations)} evaluated claims...")
        
        # Collect all contradictions
        strong_contradictions = []
        weak_contradictions = []
        neutral_count = 0
        support_count = 0
        
        for eval_result in evaluations:
            claim = eval_result['claim']
            scores = eval_result['scores']
            
            for score in scores:
                verdict = score['verdict']
                confidence = score['confidence']
                phase = score['phase']
                
                if verdict == 'CONTRADICT':
                    contradiction_info = {
                        'claim_id': claim['claim_id'],
                        'claim_text': claim['claim_text'],
                        'phase': phase,
                        'confidence': confidence,
                        'reasoning': score['reasoning']
                    }
                    
                    if confidence >= self.strong_threshold:
                        strong_contradictions.append(contradiction_info)
                        logger.warning(f"Strong contradiction found: "
                                     f"Claim {claim['claim_id']} in {phase} phase "
                                     f"(confidence: {confidence})")
                    else:
                        weak_contradictions.append(contradiction_info)
                
                elif verdict == 'SUPPORT':
                    support_count += 1
                elif verdict == 'NEUTRAL':
                    neutral_count += 1
        
        # Apply decision logic
        decision, reason = self._apply_decision_logic(
            strong_contradictions=strong_contradictions,
            weak_contradictions=weak_contradictions,
            support_count=support_count,
            neutral_count=neutral_count,
            total_evaluations=sum(len(e['scores']) for e in evaluations)
        )
        
        # Build explanation
        explanation = {
            'decision': decision.value,
            'reason': reason,
            'statistics': {
                'strong_contradictions': len(strong_contradictions),
                'weak_contradictions': len(weak_contradictions),
                'support_count': support_count,
                'neutral_count': neutral_count,
                'total_evaluations': sum(len(e['scores']) for e in evaluations)
            },
            'contradictions': strong_contradictions + weak_contradictions
        }
        
        logger.info(f"Decision: {decision.value} ({reason})")
        
        return decision, explanation
    
    def _apply_decision_logic(self,
                             strong_contradictions: List[Dict],
                             weak_contradictions: List[Dict],
                             support_count: int,
                             neutral_count: int,
                             total_evaluations: int) -> tuple[Decision, str]:
        """
        Apply constraint satisfaction logic.
        
        Returns:
            (decision, reason)
        """
        # Rule 1: Any strong contradiction → REJECT
        if strong_contradictions:
            return (
                Decision.INCONSISTENT,
                f"Found {len(strong_contradictions)} strong contradiction(s)"
            )
        
        # Rule 2: Multiple weak contradictions → REJECT
        if len(weak_contradictions) >= self.weak_threshold:
            return (
                Decision.INCONSISTENT,
                f"Found {len(weak_contradictions)} weak contradictions "
                f"(threshold: {self.weak_threshold})"
            )
        
        # Rule 3: Late-stage contradictions are particularly damning
        late_contradictions = [
            c for c in weak_contradictions 
            if c['phase'] == 'late'
        ]
        if late_contradictions:
            return (
                Decision.INCONSISTENT,
                f"Found contradiction(s) in late story phase, "
                f"indicating accumulated inconsistency"
            )
        
        # Rule 4: No contradictions found → ACCEPT
        if not weak_contradictions:
            return (
                Decision.CONSISTENT,
                f"No significant contradictions found "
                f"({support_count} supporting evidence, {neutral_count} neutral)"
            )
        
        # Default: Benefit of doubt
        return (
            Decision.CONSISTENT,
            f"Minor contradictions ({len(weak_contradictions)}) "
            f"insufficient to reject backstory"
        )


def make_decision(evaluations: List[Dict[str, Any]],
                 strong_threshold: float = 0.7,
                 weak_threshold: int = 2) -> tuple[str, Dict[str, Any]]:
    """
    Convenience function to make consistency decision.
    
    Args:
        evaluations: Output from score.py
        strong_threshold: Confidence threshold for strong contradictions
        weak_threshold: Number of weak contradictions to reject
        
    Returns:
        (decision_binary, explanation_dict)
        decision_binary: "1" (consistent) or "0" (inconsistent)
    """
    decider = ConsistencyDecider(
        strong_contradiction_threshold=strong_threshold,
        weak_contradiction_count_threshold=weak_threshold
    )
    
    decision, explanation = decider.decide(evaluations)
    
    return decision.value, explanation


if __name__ == "__main__":
    # Test decision making
    
    # Sample evaluations
    sample_evals = [
        {
            'claim': {
                'claim_id': 0,
                'claim_text': 'Character is a trained soldier',
                'claim_type': 'skill'
            },
            'scores': [
                {'verdict': 'SUPPORT', 'confidence': 0.9, 'phase': 'early',
                 'reasoning': 'Shows military training'},
                {'verdict': 'SUPPORT', 'confidence': 0.8, 'phase': 'mid',
                 'reasoning': 'Uses combat tactics'},
                {'verdict': 'CONTRADICT', 'confidence': 0.9, 'phase': 'late',
                 'reasoning': 'Explicitly states never received formal training'}
            ]
        }
    ]
    
    decision, explanation = make_decision(sample_evals)
    
    print(f"\n{'='*60}")
    print(f"DECISION: {decision}")
    print(f"REASON: {explanation['reason']}")
    print(f"{'='*60}")
    print(f"\nStatistics:")
    for key, value in explanation['statistics'].items():
        print(f"  {key}: {value}")
    
    if explanation['contradictions']:
        print(f"\nContradictions:")
        for i, contra in enumerate(explanation['contradictions'], 1):
            print(f"\n  {i}. Claim {contra['claim_id']} [{contra['phase']}]")
            print(f"     {contra['claim_text']}")
            print(f"     Confidence: {contra['confidence']}")
            print(f"     Reasoning: {contra['reasoning']}")
