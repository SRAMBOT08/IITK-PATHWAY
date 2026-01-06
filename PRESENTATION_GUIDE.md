# Presentation Guide
## Kharagpur Data Science Hackathon - Track A

**Team Preparation Document**

---

## 🎯 30-Second Elevator Pitch

> "Language models struggle with global consistency in long narratives. We built a constraint satisfaction engine that decomposes backstories into testable claims, retrieves temporal evidence from across the novel, and uses logic—not averaging—to detect impossibilities. One strong contradiction invalidates the entire backstory."

---

## 📊 5-Minute Presentation Structure

### Slide 1: The Problem (30 sec)
**What to say:**
- "Current LLMs are good at local text tasks but fail at global reasoning"
- "Example: A backstory might seem plausible paragraph-by-paragraph but become impossible when you consider the full story"
- "This isn't about similarity—it's about logical impossibility"

**Visual:** Show a timeline with contradictory events

---

### Slide 2: Our Approach (45 sec)
**What to say:**
- "We treat this as constraint satisfaction, not text similarity"
- "Key insight: Backstories make falsifiable claims about beliefs, skills, motivations"
- "If the novel makes ANY claim impossible, the backstory fails"
- "Temporal reasoning: contradictions often emerge late in the story"

**Visual:** Backstory → Claims → Evidence → Verdict pipeline diagram

---

### Slide 3: System Architecture (1 min)
**What to say:**
- "Six-stage pipeline, each stage explainable"
- Walk through: Ingest → Chunk → Decompose → Retrieve → Evaluate → Decide
- "Pathway handles full novel without truncation"
- "Embeddings find relevant passages across time"
- "LLM judges compatibility—it's NOT generating, only evaluating"
- "Final decision uses deterministic logic"

**Visual:** Architecture diagram from README

---

### Slide 4: Why This Works (1 min)
**What to say:**
- "Traditional RAG would miss temporal contradictions"
- "We explicitly track early vs. late evidence"
- "Example: Character 'has military training' supported early, contradicted late → REJECT"
- "Constraint satisfaction: one impossibility is enough"
- "Not voting, not averaging—logical falsification"

**Visual:** Example showing early support → late contradiction

---

### Slide 5: Technical Rigor (45 sec)
**What to say:**
- "Pathway for streaming ingestion (Track A requirement)"
- "SentenceTransformers (all-MiniLM-L6-v2) for semantic search"
- "Temporal chunking with position_ratio metadata"
- "GPT-4o-mini ONLY for structured evaluation"
- "Deterministic decision rules—same input always gives same output"
- "All intermediate results saved for auditability"

**Visual:** Tech stack diagram

---

### Slide 6: Results & Demo (1 min)
**What to say:**
- "Consistent backstory: Claims supported or neutral across all phases → Output 1"
- "Inconsistent backstory: Strong contradiction detected → Output 0"
- "Show example JSON output with reasoning"
- "Every decision is explainable: we can trace why"

**Visual:** Show actual output from test run

---

### Slide 7: What Makes This Novel (30 sec)
**What to say:**
- "Not chatbot, not summarization, not generation"
- "Constraint-based reasoning over long context"
- "Temporal evidence retrieval"
- "Falsification, not similarity scoring"
- "Research-minded but production-ready"

**Visual:** Comparison table: RAG vs. Our Approach

---

## 🤔 Expected Questions & Answers

### Q1: "Why not just use a long-context model like GPT-4 with 128k context?"

**Answer:**
> "Long-context models still struggle with constraint satisfaction across distant parts. They tend to focus on local coherence. Our system explicitly aggregates evidence from early, mid, and late story, ensuring temporal contradictions are caught. Also, we need deterministic, reproducible results—LLMs alone don't guarantee that."

---

### Q2: "How do you handle subjective interpretations of character consistency?"

**Answer:**
> "Great question. We focus on logical impossibilities, not subjective character traits. For example, if a backstory claims 'character is trained in martial arts' but the novel explicitly states 'he never learned to fight,' that's objective. We use confidence thresholds and require strong evidence before rejecting."

---

### Q3: "Doesn't this rely heavily on the LLM for evaluation?"

**Answer:**
> "The LLM is used only for structured judgment—SUPPORT, NEUTRAL, or CONTRADICT. It's not generating text or reasoning chains. Think of it like a compiler checking syntax: we give it clear inputs and expect deterministic outputs. The actual decision logic is rule-based."

---

### Q4: "How do you ensure Pathway is meaningfully used, not just for show?"

**Answer:**
> "Pathway handles our full-novel ingestion without truncation, preserving strict temporal ordering. In production, this architecture could handle streaming updates, multiple novels, or real-time consistency checking. We demonstrate framework proficiency while keeping the solution practical."

---

### Q5: "What happens if there's no contradiction but also no support?"

**Answer:**
> "If all claims are NEUTRAL, we output 1 (consistent). The philosophy is: absence of contradiction is acceptance. We're testing for impossibility—if the novel doesn't make the backstory impossible, it's plausible."

---

### Q6: "How do you handle character development? People change over time."

**Answer:**
> "Exactly why we use temporal phases. We expect claims about skills or history to be stable, but traits can evolve. Our contradiction detection looks for impossibilities, not evolution. 'Character became braver' is fine. 'Character learned to fight' when the story says 'never trained' is not."

---

### Q7: "Why not use fine-tuned models or RAG-enhanced LLMs?"

**Answer:**
> "Fine-tuning requires labeled data we don't have for this specific task. Standard RAG lacks temporal reasoning and constraint logic. Our modular pipeline is transparent, debuggable, and doesn't rely on black-box fine-tuning. Judges can understand exactly how decisions are made."

---

### Q8: "Can you explain a failure case?"

**Answer:**
> "If the novel is ambiguous or the LLM misinterprets evidence, we might get false contradictions. We mitigate this with confidence thresholds and requiring strong evidence. Also, if claims are too vague ('character is complex'), evaluation becomes subjective. That's why decomposition quality matters."

---

## 🎨 Visual Aids to Prepare

1. **Pipeline Diagram**: 6 boxes showing data flow
2. **Timeline Visualization**: Early/Mid/Late phases with evidence
3. **Example Claim Evaluation**: Show SUPPORT vs. CONTRADICT
4. **Tech Stack Icons**: Pathway, SentenceTransformers, Gemini
5. **Results Screenshot**: Actual CSV and JSON output
6. **Comparison Table**: Our approach vs. alternatives

---

## 🚀 Demo Strategy

**Live Demo (if time permits):**
1. Show two backstories (one consistent, one not)
2. Run pipeline on both
3. Show intermediate outputs (claims, evidence, scores)
4. Show final decision with explanation

**Backup (if demo fails):**
- Have pre-recorded screen recording
- Have static screenshots of each stage
- Have printed JSON outputs

---

## 💡 Key Differentiators to Emphasize

✅ **Temporal Reasoning**: We explicitly track when evidence appears  
✅ **Constraint Logic**: One impossibility falsifies the backstory  
✅ **Explainability**: Every decision is traceable  
✅ **Modularity**: Each stage is testable independently  
✅ **Determinism**: Same input → same output  
✅ **Long Context**: Full novel, no truncation  
✅ **Research + Practical**: Novel approach, production-ready code  

---

## 🎤 Body Language & Delivery Tips

- **Confidence**: You've built something technically solid
- **Enthusiasm**: Show you understand the problem deeply
- **Clarity**: Use simple language, then add technical depth
- **Preparedness**: Know your code inside-out
- **Honesty**: If you don't know something, say "Great question, we'd explore that in production"

---

## 📝 One-Page Leave-Behind

Prepare a one-page handout with:
- Problem statement (2 sentences)
- Architecture diagram
- Key innovation: "Constraint satisfaction with temporal evidence"
- Tech stack
- GitHub/project link
- Contact info

---

## ⏱️ Time Management

| Section | Time | 
|---------|------|
| Problem | 30s |
| Approach | 45s |
| Architecture | 1m |
| Why It Works | 1m |
| Technical Details | 45s |
| Demo/Results | 1m |
| Conclusion | 30s |
| **Buffer** | 30s |
| **Total** | ~5 min |

Practice to stay under 5 minutes. Judges may cut you off.

---

## 🏆 Closing Statement

> "We've built a production-ready system that solves global consistency through explicit reasoning, not black-box generation. It's explainable, deterministic, and grounded in constraint logic. Every stage is modular and testable. This isn't just a hackathon prototype—it's a foundation for narrative understanding systems. Thank you."

---

## 📧 Follow-Up Materials

After presentation, be ready to share:
- GitHub repository
- Detailed JSON outputs
- Module documentation
- Test results on sample data

---

**Remember**: You understand this problem better than anyone in the room. Show it.

Good luck! 🚀
