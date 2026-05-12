# v1.0 to v2.0 Migration Guide

## Summary of Changes

### Architecture Transformation

**v1.0 (Old):**
```
blog_generator.py (single file, 399 lines)
├── translate_and_optimize_query()
├── conduct_deep_research()
├── generate_blog_post()
└── main()
```

**v2.0 (New):**
```
Modular Structure (4 layers, 16 files)
├── config/          # Configuration
├── core/            # Business logic
├── services/        # API wrappers
└── utils/           # Helpers
```

---

## New Features

### 1. Recursive Research

**Old System:**
- Single query -> 10 sources
- No depth
- Manual gap analysis

**New System:**
```python
# Automatic flow
Initial Research (10 sources)
    |
AI Gap Analysis -> identify gaps
    |
Sub-Query 1 (10 sources)
Sub-Query 2 (10 sources)
Sub-Query 3 (10 sources)
    |
Re-Analysis -> Coverage: 0.70
    |
Max iterations (1) -> Stop
    |
Consolidation -> 28+ sources
```

**Result:** 180% more research data

---

### 2. Modular Architecture

**Benefits:**

| Feature | v1.0 | v2.0 |
|---------|------|------|
| **Code organisation** | Single file | 4 layers |
| **Testability** | Difficult | Easy |
| **Model switching** | Edit code | Change config |
| **Debugging** | Complex | Per-module |
| **Reusability** | Low | High |

**Example: Model Switching**

```python
# v1.0: Required code changes
def generate_blog_post(...):
    model = "deepseek/deepseek-r1"  # Hard-coded

# v2.0: Config-only change
# config/settings.py
CONTENT_GENERATION_MODELS = [
    "anthropic/claude-3-opus",  # Add new model
    "deepseek/deepseek-r1"
]
```

---

### 3. Gap Analysis

**New Prompt Output:**

```python
# core/analyzer.py -> GapAnalyzer class

Analysis output:
{
  "is_sufficient": false,
  "coverage_score": 0.60,
  "missing_aspects": [
    "diagnostic procedures",
    "complications and risks"
  ],
  "recommended_sub_queries": [
    "What are the diagnostic tests for Coeliac Disease?",
    "What are the complications of untreated Coeliac?"
  ]
}
```

**Smart Stopping Conditions:**
- Coverage >= 0.75 -> Stop
- Max iterations reached -> Stop
- No sub-queries generated -> Stop

---

### 4. Improved Logging

**Old System:**
```python
print(f"Translated: {query_en}")
```

**New System:**
```python
# utils/logger.py
logger.section("RECURSIVE RESEARCH ENGINE")
logger.step(1, 3, "Initial Research")
logger.success("Research complete!")
logger.warning("Coverage Score: 0.60")
logger.error("Search failed")
```

**Coloured Output:**
- Section headers
- Success (green)
- Warning (yellow)
- Error (red)
- Research steps
- File save events

---

### 5. Retry & Fallback Mechanism

**Old System:**
```python
# Manual retry in every function
for attempt in range(max_retries):
    try:
        result = client.chat.completions.create(...)
        break
    except:
        time.sleep(wait_time)
        wait_time *= 2
```

**New System:**
```python
# utils/retry_handler.py
retry_handler.execute_with_retry(func, *args)
# Automatic exponential backoff

# services/openrouter_client.py
generate_with_fallback(models=[model1, model2, model3])
# First fails -> try second
```

---

## File Comparison

### Old Structure (v1.0)
```
blog_generator.py              # 399 lines - everything here
requirements.txt
.env
README.md
```

### New Structure (v2.0)
```
config/
├── __init__.py
├── settings.py                # API keys, model config
└── prompts.py                 # All prompt templates

core/
├── __init__.py
├── translator.py              # Translation logic
├── researcher.py              # Recursive research
├── analyzer.py                # Gap analysis
└── generator.py               # Content generation

services/
├── __init__.py
├── openrouter_client.py       # OpenRouter wrapper
└── hybrid_researcher.py       # DuckDuckGo + Wikipedia + Trafilatura

utils/
├── __init__.py
├── retry_handler.py           # Retry logic
├── file_manager.py            # File I/O
└── logger.py                  # Logging

scripts/
├── debug_ddg.py               # DuckDuckGo debug
├── debug_google.py            # Google debug
└── list_models.py             # List available models

main.py                        # Orchestration
```

**Total:** ~1,700 lines (modular, clean, testable)

---

## Usage Changes

### Command Line

**v1.0:**
```bash
python blog_generator.py
# Interactive mode (prompts for topic)
```

**v2.0:**
```bash
# Command-line argument
python main.py "Çölyak Hastalığı Nedir?"

# Options
python main.py "Topic" --verbose
python main.py "Topic" --no-save
python main.py  # Interactive mode
```

---

### API Configuration

**v1.0:**
```python
# Inside blog_generator.py
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
# Hard-coded model names
```

**v2.0:**
```python
# config/settings.py - single source of truth
class Settings:
    OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

    TRANSLATION_MODEL = "meta-llama/llama-3.1-8b-instruct"
    GAP_ANALYSIS_MODEL = "meta-llama/llama-3.1-70b-instruct"
    CONTENT_GENERATION_MODELS = [...]

    MAX_RESEARCH_ITERATIONS = 1
    MIN_COVERAGE_SCORE = 0.75
```

---

### Prompt Management

**v1.0:**
```python
# String inline in blog_generator.py
prompt = f"""You are a professional SEO...
{user_topic_tr}
..."""
```

**v2.0:**
```python
# config/prompts.py - centralised management
class Prompts:
    TRANSLATION = """..."""
    GAP_ANALYSIS = """..."""
    CONTENT_GENERATION = """..."""
    CONSOLIDATION = """..."""

    @classmethod
    def get_translation_prompt(cls, topic_tr: str) -> str:
        return cls.TRANSLATION.format(topic_tr=topic_tr)
```

**Benefit:** No code changes required to edit prompts.

---

## Performance Comparison

### Test: "Çölyak Hastalığı Nedir?"

| Metric | v1.0 | v2.0 | Difference |
|--------|------|------|------------|
| **Research Queries** | 1 | 4 | +300% |
| **Unique Sources** | 10 | 28 | +180% |
| **Iterations** | 0 | 2 | — |
| **AI Analysis** | No | Yes | — |
| **Word Count** | ~600 | ~816 | +36% |
| **Run Time** | ~45s | ~2m 40s | +256% |

**Note:** Longer run time = deeper research.

---

## Development Improvements

### 1. Adding a New Model

**v1.0:**
```python
# Open blog_generator.py
# Find model_name variables and update each occurrence (3-4 places)
```

**v2.0:**
```python
# config/settings.py only
CONTENT_GENERATION_MODELS = [
    "new-provider/model-name",  # Add here
    "deepseek/deepseek-r1"
]
```

---

### 2. Changing a Prompt

**v1.0:**
```python
# Search inside blog_generator.py
# Find the prompt string around line 150
# Edit it
```

**v2.0:**
```python
# config/prompts.py
class Prompts:
    CONTENT_GENERATION = """
    Write your new prompt here
    """
```

---

### 3. Adding Logging

**v1.0:**
```python
print("Operation successful")
```

**v2.0:**
```python
from utils.logger import Logger

logger = Logger()
logger.success("Operation successful")
logger.warning("Caution!")
logger.error("An error occurred")
logger.section("NEW SECTION")
```

---

### 4. Retry Logic

**v1.0:**
```python
# Rewritten in every function
for attempt in range(retries):
    try:
        # ...
    except:
        time.sleep(...)
```

**v2.0:**
```python
from utils.retry_handler import RetryHandler

retry = RetryHandler()
result = retry.execute_with_retry(func, *args)
```

---

## Migration Checklist

- [x] Modular structure created
- [x] Recursive research added
- [x] Gap analysis integrated
- [x] Retry & fallback mechanism
- [x] Coloured logging system
- [x] File management (blog + research records)
- [x] Command-line arguments
- [x] Metadata tracking
- [x] Prompt validation
- [x] Model fallback

---

## Planned Improvements

1. **Web UI** (Streamlit)
   - Browser-based usage
   - Real-time logging
   - Research visualisation

2. **Multi-Language Support**
   - EN, DE, FR, AR
   - Automatic language detection

3. **Advanced Analytics**
   - SEO score calculation
   - Competitor content comparison
   - Keyword density analysis

4. **Export Options**
   - PDF (formatted)
   - DOCX (Word)
   - Direct publish to Medium / WordPress

5. **Image Integration**
   - Automatic images via DALL-E
   - Stock photo search
   - Infographic generation

---

## Further Reading

- **README.md**: Detailed usage guide
- **config/prompts.py**: All prompt templates
- **config/settings.py**: Configuration options

---

## Support

For questions:
- GitHub Issues

**Happy migrating!**
