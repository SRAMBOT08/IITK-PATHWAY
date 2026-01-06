# Backstory Consistency Evaluation System

A production-grade system for evaluating consistency between character backstories and narrative text in 100,000+ word novels. Built for the IIT Kharagpur Data Science Hackathon - Track A.

## Overview

This system uses a constraint satisfaction approach to evaluate whether a character's backstory remains consistent throughout a long-form narrative. Instead of similarity matching, it treats backstories as falsifiable hypotheses that must hold across temporal progression.

### Architecture

**6-Stage Pipeline:**

1. **Ingestion** - Pathway framework for streaming data processing
2. **Chunking** - Temporal segmentation with phase markers (early/mid/late)
3. **Claim Decomposition** - LLM-based extraction of atomic testable claims
4. **Evidence Retrieval** - Semantic search with temporal distribution
5. **Compatibility Scoring** - LLM-as-judge evaluation (SUPPORT/NEUTRAL/CONTRADICT)
6. **Global Decision** - Threshold-based consistency verdict

### Key Features

- Pathway framework integration for scalable data ingestion
- Temporal-aware chunking preserves narrative progression
- Semantic embeddings via SentenceTransformers (all-MiniLM-L6-v2)
- Google Gemini LLM for structured reasoning
- Handles 100,000+ word documents efficiently
- Docker-based deployment for reproducibility

## Requirements

- Docker Desktop (Windows) or Docker Engine (Linux/macOS)
- Google Gemini API key
- Python 3.10+ (for local development)

## Installation

### Quick Start (Docker - Recommended)

```bash
# 1. Clone repository
git clone <repository-url>
cd <repository-name>

# 2. Build Docker image
docker build -t backstory-evaluator .

# 3. Set API key
export GEMINI_API_KEY="your_api_key_here"

# 4. Run pipeline
docker run --rm \
  -e GEMINI_API_KEY=$GEMINI_API_KEY \
  backstory-evaluator \
  --story-id test \
  --novel novel.txt \
  --backstory backstory.txt \
  --num-claims 8
```

### Local Development (Linux/macOS)

```bash
# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.template .env
# Edit .env with your API key

# Run pipeline
python src/main.py \
  --story-id test \
  --novel novel.txt \
  --backstory backstory.txt \
  --num-claims 8
```

Note: Pathway framework requires Linux or macOS. Windows users must use Docker.

## Usage

### Input Format

Place input files in the `data/` directory:

- `data/novel.txt` - Full novel text (100k+ words supported)
- `data/backstory.txt` - Character backstory to evaluate

### Running Evaluation

```bash
python src/main.py \
  --story-id <unique_id> \
  --novel <novel_filename> \
  --backstory <backstory_filename> \
  --num-claims <number_of_claims> \
  --model gemini-2.5-flash
```

### Output

- `results.csv` - Binary predictions (0 = inconsistent, 1 = consistent)
- `<story_id>_details.json` - Full evaluation trace with reasoning

Example output structure:
```json
{
  "story_id": "test",
  "prediction": 1,
  "explanation": "No significant contradictions found",
  "claims": [...],
  "evaluations": [...]
}
```

## Project Structure

```
.
├── src/
│   ├── main.py           # Pipeline orchestration
│   ├── ingest.py         # Pathway-based data ingestion
│   ├── chunk.py          # Temporal chunking
│   ├── claims.py         # Backstory decomposition
│   ├── retrieve.py       # Evidence retrieval
│   ├── score.py          # Claim evaluation
│   └── decide.py         # Global decision logic
├── data/
│   ├── novel.txt         # Input novel
│   └── backstory.txt     # Input backstory
├── Dockerfile            # Container configuration
├── docker-compose.yml    # Multi-container setup
├── requirements.txt      # Python dependencies
└── README.md             # This file
```

## Technical Details

### Pathway Integration

The system uses Pathway's streaming framework for:
- Real-time data ingestion from filesystem
- Incremental processing of large documents
- Scalable handling of 100k+ word narratives

### Evaluation Methodology

**Claim Decomposition:**
- LLM extracts 5-10 atomic, testable claims
- Each claim tagged by type (belief/trait/history/skill/motivation)
- Claims must be independently verifiable

**Evidence Retrieval:**
- Semantic similarity search via embeddings
- Temporal distribution across narrative phases
- Top-k relevant passages per claim

**Scoring:**
- LLM evaluates claim-evidence compatibility
- Three-way verdict: SUPPORT / NEUTRAL / CONTRADICT
- Confidence scores for uncertainty quantification

**Decision Logic:**
- Strong contradiction threshold: 70% contradicting evidence
- Weak contradiction threshold: 2+ contradicting verdicts
- Binary output: 0 (inconsistent) or 1 (consistent)

## Configuration

### Environment Variables

```bash
GEMINI_API_KEY=your_api_key_here
```

### Pipeline Parameters

- `--chunk-size`: Tokens per chunk (default: 1000)
- `--num-claims`: Claims to extract (default: 8)
- `--evidence-per-phase`: Passages per temporal phase (default: 3)
- `--model`: LLM model (default: gemini-2.5-flash)

## Development

### Running Tests

```bash
python test.py
```

### Code Structure

Each module is self-contained with clear interfaces:
- Type hints throughout
- Comprehensive docstrings
- Logging at INFO level
- Error handling with graceful fallbacks

## Limitations

- Requires API quota management (Gemini free tier: 20 requests/day)
- Pathway framework not supported on Windows (use Docker)
- Processing time scales with document length and claim count

## License

MIT License - See LICENSE file for details

## Acknowledgments

Built for IIT Kharagpur Data Science Hackathon - Track A

**Technologies:**
- Pathway - Streaming data framework
- Google Gemini - Language model
- SentenceTransformers - Semantic embeddings
- Docker - Containerization
