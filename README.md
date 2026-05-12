# Deep Research Blog Generator v2.0

**Modular, Recursive-Research-Powered Blog Writing Tool**

> An AI-powered tool that automatically conducts in-depth research on Turkish topics and produces SEO-optimised, comprehensive blog posts.

## What's New (v2.0)

### Modular Architecture
- Layered structure: `config`, `core`, `services`, `utils`
- Each module is independently testable
- Easy maintenance and extension

### Recursive Research
1. **Initial Research** — broad search via DuckDuckGo + Wikipedia
2. **Gap Analysis** — AI identifies missing subtopics
3. **Deep Dive** — new searches for each gap (max 1 iteration by default)
4. **Consolidation** — merge all collected data
5. **Content Generation** — produce a comprehensive blog post

### Typical Results
- 28+ unique sources
- 2 automatic research iterations
- 70% AI-evaluated coverage score
- ~816-word professional article

---

## Project Structure

```
deep-research-blog-generator/
├── config/                    # Configuration
│   ├── settings.py           # API keys, model config
│   └── prompts.py            # All AI prompts (Turkish output prompts — do not translate)
│
├── core/                      # Core business logic
│   ├── translator.py         # TR -> EN translation
│   ├── researcher.py         # Recursive research engine
│   ├── analyzer.py           # Gap analysis
│   └── generator.py          # Content generation
│
├── services/                  # API clients
│   ├── openrouter_client.py  # OpenRouter wrapper
│   └── hybrid_researcher.py  # DuckDuckGo + Wikipedia + Trafilatura
│
├── utils/                     # Helpers
│   ├── retry_handler.py      # Exponential backoff
│   ├── file_manager.py       # File I/O
│   └── logger.py             # Coloured logging
│
├── scripts/                   # Debug / utility scripts
│   ├── debug_ddg.py
│   ├── debug_google.py
│   └── list_models.py
│
├── main.py                    # Main orchestration
├── .env.example               # Environment variable template
├── requirements.txt
└── LICENSE
```

---

## Quick Start

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure API keys

Copy `.env.example` to `.env` and fill in your keys:

```bash
cp .env.example .env
```

```env
# Required
OPENROUTER_API_KEY=sk-or-v1-your-key-here

# Optional (used only by the Gemini grounding client)
GEMINI_API_KEY=your-gemini-api-key-here
```

### 3. Run

**Command-line:**
```bash
# Basic usage (Turkish topic as input)
python main.py "Yapay Zeka Nedir?"

# With verbose logging
python main.py "Çölyak Hastalığı Nedir?" --verbose

# Print to console only, do not save to file
python main.py "Blockchain Teknolojisi" --no-save
```

**Interactive mode:**
```bash
python main.py
# Prompts for topic input
```

---

## Recursive Research Flow

### Step 1: Initial Research
```
Topic: "Çölyak Hastalığı Nedir?"
    |
Translation: "What is Coeliac Disease: causes, symptoms..."
    |
DuckDuckGo + Wikipedia Search -> 10+ sources
```

### Step 2: Gap Analysis
```
AI Analysis: "Coverage Score: 0.60 (Medium)"
Missing:
  - Detailed symptoms
  - Treatment options
  - Lifestyle changes
    |
Generate 3 new sub-queries
```

### Step 3: Deep Dive
```
Sub-Query 1: "Common symptoms in adults..."   -> 10 sources
Sub-Query 2: "Treatment options including..." -> 10 sources
Sub-Query 3: "Lifestyle changes for..."       -> 10 sources
    |
Total: 40+ sources
```

### Step 4: Re-Analysis
```
AI Analysis: "Coverage Score: 0.70 (Medium)"
Max iterations (1) reached -> Stop
```

### Step 5: Content Generation
```
All research data -> DeepSeek R1 model
    |
~816-word comprehensive blog post
```

---

## Configuration

### Model Options

Configured in `config/settings.py`:

```python
# Translation
TRANSLATION_MODEL = "meta-llama/llama-3.1-8b-instruct"

# Gap analysis
GAP_ANALYSIS_MODEL = "meta-llama/llama-3.1-70b-instruct"

# Content generation (with fallback)
CONTENT_GENERATION_MODELS = [
    "deepseek/deepseek-r1",           # First preference
    "meta-llama/llama-3.1-70b-instruct",
    "meta-llama/llama-3.1-8b-instruct"
]
```

### Research Settings

```python
MAX_RESEARCH_ITERATIONS = 1      # Maximum iteration count
MIN_COVERAGE_SCORE = 0.75        # Minimum coverage score threshold
```

### Retry & Timeout

```python
MAX_RETRIES = 5                  # Retry count for API errors
INITIAL_RETRY_WAIT = 2           # Initial wait (seconds)
MAX_RETRY_WAIT = 64              # Maximum wait (seconds)
```

---

## Example Output

**File:** `generated_blogs/blog_Colyak_Hastaligi_Nedir__20251218_203219.md`

**Summary:**
- 816 words
- 28 unique sources
- 2 research iterations
- ~2 min 40 sec generation time

**How to view:**
```bash
cat generated_blogs/blog_Colyak_Hastaligi_Nedir__20251218_203219.md
```

---

## Comparison with v1.0

| Feature | v1.0 (Old) | v2.0 (New) |
|---------|------------|------------|
| **Architecture** | Monolithic | Modular (4 layers) |
| **Research** | Single query | Recursive (configurable) |
| **Sources** | ~10 | ~28-40 |
| **Gap Analysis** | No | Yes (AI-based) |
| **Maintainability** | Difficult | Easy |
| **Testability** | Low | High |
| **Error Tolerance** | Medium | High (retry, fallback) |

---

## Troubleshooting

### API Errors

**429 Rate Limit:**
- Automatic retry kicks in
- Exponential backoff (2s -> 64s)

**Model Not Found:**
- Fallback system tries alternative models
- Check logs to see which model succeeded

### Empty Output

```bash
# Enable verbose mode
python main.py "Topic" --verbose

# Inspect research files
cat research_data/research_*.md
```

### Prohibited Terms Warning

```
Warning: Found prohibited terms: ['TL', 'indirim']
```

This is normal — the system validates generated content. Edit the prompt in `config/prompts.py` if needed.

---

## Usage Examples

### Medical Content
```bash
python main.py "Tip 2 Diyabet Nedir?"
python main.py "Kardiyovasküler Hastalıklar"
```

### Technology
```bash
python main.py "Kuantum Bilgisayarlar Nedir?"
python main.py "Web3 ve Blockchain"
```

### Education
```bash
python main.py "Fotosentez Nedir?"
python main.py "Osmanlı İmparatorluğu Tarihi"
```

### Finance
```bash
python main.py "Bitcoin Nasıl Çalışır?"
python main.py "Hisse Senedi Yatırımı"
```

---

## Roadmap

- [ ] Web UI (Streamlit / Gradio)
- [ ] PDF / DOCX export
- [ ] Multi-language support (EN, DE, FR)
- [ ] Image generation (DALL-E integration)
- [ ] SEO analysis score
- [ ] Competitor content comparison

---

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/new-feature`)
3. Commit your changes (`git commit -m 'Add new feature'`)
4. Push to the branch (`git push origin feature/new-feature`)
5. Open a Pull Request

---

## License

MIT License — see [LICENSE](LICENSE) for details.

---

## Contact

Open an issue for questions or bug reports.

---

**If you find this useful, please give it a star!**
