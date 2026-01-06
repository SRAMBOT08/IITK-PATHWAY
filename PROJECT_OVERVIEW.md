# Project Overview & Quick Reference
## Backstory Consistency Evaluation System

**Kharagpur Data Science Hackathon - Track A**  
**Final Round Submission**

---

## 📂 Complete File Structure

```
IIT-K/
│
├── 📄 README.md                      # Comprehensive documentation
├── 📄 PRESENTATION_GUIDE.md          # Presentation preparation
├── 📄 PROJECT_OVERVIEW.md            # This file
├── 📄 requirements.txt               # Python dependencies
├── 📄 .gitignore                     # Git ignore rules
├── 📄 .env.template                  # Environment template
├── 📄 test.py                        # Quick environment test
├── 📄 run_examples.py                # Run demo scenarios
│
├── 📁 data/
│   ├── novel.txt                     # Sample novel (3000+ words)
│   ├── backstory.txt                 # Consistent backstory example
│   └── backstory_inconsistent.txt    # Inconsistent backstory example
│
└── 📁 src/
    ├── ingest.py                     # Stage 1: Pathway ingestion
    ├── chunk.py                      # Stage 2: Temporal chunking
    ├── claims.py                     # Stage 3: Claim decomposition
    ├── retrieve.py                   # Stage 4: Evidence retrieval
    ├── score.py                      # Stage 5: Claim evaluation
    ├── decide.py                     # Stage 6: Global decision
    └── main.py                       # Pipeline orchestration
```

---

## 🚀 Quick Start Commands

### Setup
```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Set API key
export GEMINI_API_KEY='your-key-here'  # Linux/Mac
   $env:GEMINI_API_KEY='your-key-here'    # Windows PowerShell

# 3. Test environment
python test.py
```

### Run Pipeline
```bash
# Run on sample data
cd src
python main.py --story-id story_001

# Run both examples
cd ..
python run_examples.py

# Custom run
python src/main.py \
  --story-id my_story \
  --novel my_novel.txt \
  --backstory my_backstory.txt \
  --data-dir data \
  --model gpt-4o-mini \
  --num-claims 8
```

---

## 🎯 System Design at a Glance

### Input
- **Novel**: Full text (100k+ words, no truncation)
- **Backstory**: Proposed character history

### Output
- **CSV**: `story_id, prediction` (0 = inconsistent, 1 = consistent)
- **JSON**: Detailed reasoning and intermediate results

### Pipeline Stages

1. **INGEST** (ingest.py)
   - Load full novel using Pathway
   - No truncation, preserve ordering
   - Extract metadata

2. **CHUNK** (chunk.py)
   - Split into 800-1200 token chunks
   - Tag with position_ratio (0.0-1.0)
   - Classify: early/mid/late

3. **DECOMPOSE** (claims.py)
   - Backstory → 5-8 atomic claims
   - Types: belief, motivation, skill, trait, history
   - Each claim is falsifiable

4. **RETRIEVE** (retrieve.py)
   - For each claim, get evidence from each phase
   - Use embeddings (SentenceTransformers)
   - Top-k per phase (default: 3)

5. **EVALUATE** (score.py)
   - LLM judges claim vs. evidence
   - Output: SUPPORT / NEUTRAL / CONTRADICT
   - Confidence: 0.0-1.0

6. **DECIDE** (decide.py)
   - Constraint satisfaction logic
   - Any strong contradiction → REJECT (0)
   - Multiple weak contradictions → REJECT (0)
   - Otherwise → ACCEPT (1)

---

## 🧠 Core Algorithm

```python
def evaluate_backstory(novel, backstory):
    # 1. Decompose backstory
    claims = extract_claims(backstory)
    
    # 2. For each claim
    for claim in claims:
        # Get evidence from each narrative phase
        early_evidence = retrieve(claim, phase='early')
        mid_evidence = retrieve(claim, phase='mid')
        late_evidence = retrieve(claim, phase='late')
        
        # Evaluate each phase
        early_verdict = evaluate(claim, early_evidence)
        mid_verdict = evaluate(claim, mid_evidence)
        late_verdict = evaluate(claim, late_evidence)
        
        # Check for contradictions
        if any_strong_contradiction([early_verdict, mid_verdict, late_verdict]):
            return 0  # INCONSISTENT
    
    return 1  # CONSISTENT
```

---

## 🔑 Key Innovations

1. **Temporal Evidence Retrieval**
   - Not just "find relevant passages"
   - Find evidence from EARLY, MID, and LATE
   - Contradictions often emerge over time

2. **Constraint Satisfaction**
   - Not averaging or voting
   - One impossibility falsifies backstory
   - Logical reasoning, not similarity

3. **Atomic Claims**
   - Backstory → testable hypotheses
   - Each claim independently verifiable
   - Clear success/failure criteria

4. **Explainability**
   - Every decision traceable
   - Intermediate results saved
   - Human-readable reasoning

---

## 📊 Tech Stack Justification

| Technology | Why We Use It |
|------------|---------------|
| **Pathway** | Full-novel ingestion, temporal ordering, Track A requirement |
| **SentenceTransformers** | Fast, efficient embeddings for semantic search |
| **OpenAI GPT-4o-mini** | Structured evaluation (not generation), cost-effective |
| **Tiktoken** | Token counting for chunk sizing |
| **Pandas** | CSV output handling |
| **NumPy/scikit-learn** | Vector operations, similarity computation |

---

## 🎓 Example Walkthrough

### Consistent Backstory
```
Backstory: "Marcus grew up in a large family, seeking solitude..."

Claims extracted:
1. [trait] Marcus values isolation and solitude
2. [history] Marcus came from urban environment
3. [skill] Marcus learned weather prediction through observation

Evidence:
- Early: "seeking refuge from troubled past in the city" ✓
- Mid: "content with books and rhythm of tides" ✓
- Late: "couldn't stay away from the sea" ✓

Decision: 1 (CONSISTENT)
Reason: No contradictions found, all claims supported or neutral
```

### Inconsistent Backstory
```
Backstory: "Marcus was a Royal Navy officer, trained in meteorology..."

Claims extracted:
1. [history] Marcus served in Royal Navy
2. [skill] Marcus had formal meteorological training
3. [trait] Marcus was social and thrived on camaraderie

Evidence:
- Early: "learned the language of storms" (observation, not training)
- Mid: "unused to company, was reluctant" (contradicts social nature) ✗
- Late: Novel states "learned on the job" (contradicts formal training) ✗

Decision: 0 (INCONSISTENT)
Reason: Multiple contradictions detected - social nature and training claims falsified
```

---

## 📈 Performance Characteristics

- **Deterministic**: Same input → same output (temperature=0)
- **Reproducible**: All random seeds controllable
- **Scalable**: Handles 100k+ word novels
- **Efficient**: ~30-60 seconds per story (with API latency)
- **Explainable**: Full reasoning chain available

---

## 🧪 Testing

### Module Tests
```bash
# Test each module independently
python src/ingest.py      # Test novel loading
python src/chunk.py       # Test chunking
python src/claims.py      # Test claim extraction
python src/retrieve.py    # Test retrieval
python src/score.py       # Test evaluation
python src/decide.py      # Test decision logic
```

### Integration Test
```bash
python test.py           # Full environment check + quick test
```

### Example Scenarios
```bash
python run_examples.py   # Run both consistent/inconsistent examples
```

---

## 🎤 Presentation Checklist

Before presenting:
- [ ] Read PRESENTATION_GUIDE.md
- [ ] Test pipeline on sample data
- [ ] Prepare architecture diagram
- [ ] Prepare example outputs (JSON, CSV)
- [ ] Practice 5-minute explanation
- [ ] Prepare answers to expected questions
- [ ] Have backup: screenshots if demo fails
- [ ] Test Gemini API key is working
- [ ] Know your module interfaces by heart

---

## 🔧 Configuration Options

### Environment Variables
```bash
GEMINI_API_KEY          # Required: Your Gemini API key
MODEL                   # Optional: Default gemini-1.5-flash
NUM_CLAIMS              # Optional: Default 8
CHUNKS_PER_PHASE        # Optional: Default 3
```

### Pipeline Parameters
- `target_tokens`: Chunk size (default: 1000)
- `overlap_tokens`: Chunk overlap (default: 100)
- `num_claims`: Claims to extract (default: 8)
- `top_k_per_phase`: Evidence chunks per phase (default: 3)
- `strong_threshold`: Contradiction confidence threshold (default: 0.7)
- `weak_threshold`: Max weak contradictions (default: 2)

---

## 📝 Output Files

### Generated Files
- `results.csv` - Final predictions
- `{story_id}_details.json` - Full reasoning trace
- Individual module test outputs (when running tests)

### CSV Format
```csv
story_id,prediction
story_001,1
story_002,0
```

### JSON Format
```json
{
  "story_id": "story_001",
  "num_chunks": 127,
  "claims": [...],
  "evaluations": [...],
  "decision": {
    "decision": "1",
    "reason": "...",
    "statistics": {...},
    "contradictions": []
  }
}
```

---

## 🐛 Troubleshooting

### "GEMINI_API_KEY not set"
```bash
export GEMINI_API_KEY='your-key'     # Linux/Mac
$env:GEMINI_API_KEY='your-key'       # Windows
```

### "Module not found"
```bash
pip install -r requirements.txt
```

### "Novel file not found"
Ensure files are in `data/` directory:
- `data/novel.txt`
- `data/backstory.txt`

### Import errors
```bash
# Make sure you're in the right directory
cd IIT-K
python src/main.py  # Not just 'python main.py'
```

---

## 🎯 Track A Requirements - Compliance Checklist

- [x] **Uses Pathway meaningfully**: Ingestion, streaming architecture
- [x] **Handles full novels**: No truncation, preserves ordering
- [x] **Deterministic output**: temperature=0, reproducible
- [x] **Correct tech stack**: Python, Pathway, SentenceTransformers, Gemini
- [x] **CSV output format**: story_id, prediction
- [x] **Explainable system**: Every decision traceable
- [x] **Modular architecture**: 6 independent stages
- [x] **Production-ready**: Error handling, logging, documentation

---

## 🏆 Competitive Advantages

1. **Novel Approach**: Constraint satisfaction, not similarity
2. **Temporal Reasoning**: Explicit early/mid/late phase tracking
3. **Explainability**: Full reasoning trace available
4. **Modularity**: Each stage independently testable
5. **Research Quality**: Novel contribution to narrative understanding
6. **Engineering Quality**: Clean code, comprehensive docs

---

## 📚 Additional Resources

- `README.md` - Full technical documentation
- `PRESENTATION_GUIDE.md` - Presentation preparation
- Module docstrings - Detailed API documentation
- `test.py` - Environment verification
- `run_examples.py` - Example scenarios

---

## 🤝 Final Thoughts

This system represents a research-minded but practical approach to global narrative consistency. It's not a black box—every decision is explainable. It's not heuristic—it's based on logical constraint satisfaction. And it's not a prototype—it's production-ready code.

**The key insight**: Backstories are hypotheses. Novels are evidence. Our job is falsification, not validation.

Good luck with your presentation! 🚀

---

*Last updated: January 2026*
