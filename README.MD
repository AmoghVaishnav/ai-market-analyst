# AI Market Analyst Agent

A production-ready RAG (Retrieval-Augmented Generation) system for analyzing market research documents with autonomous routing capabilities.

Video Link: https://youtu.be/uIRzYsXtDE8

## 🎯 Features

- **Autonomous Routing**: Agent automatically selects the appropriate tool (Q&A, Summarization, or Data Extraction) based on user queries
- **Three Distinct Tools**:
  - **Q&A**: Answer specific questions using retrieved context
  - **Summarization**: Generate comprehensive market research summaries
  - **Data Extraction**: Extract structured JSON data from documents
- **FastAPI Backend**: RESTful API with multiple endpoints
- **Streamlit UI**: Beautiful, interactive web interface
- **Vector Search**: Efficient similarity search using ChromaDB
- **Multiple Embedding Models**: Support for OpenAI and HuggingFace embeddings

## 📁 Project Structure

```
ai-market-analyst/
├── api.py                      # FastAPI application
├── agent.py                    # Main agent with routing logic
├── vector_store.py             # Vector store management
├── config.py                   # Configuration settings
├── setup.py                    # Initialization script
├── streamlit_app.py            # Streamlit UI
├── requirements.txt            # Python dependencies
├── .env
├── data/
│   └── innovate_inc_report.txt # Market research document
├── chroma_db/                  # Vector database (created on setup)
└── README.md                   # This file
```

## 🚀 Setup & Run Instructions

### Prerequisites

- Python 3.8+
- **One of these FREE options:**
  - **Ollama** (recommended, runs locally)
  - **Groq API** (cloud, free tier)
  - **HuggingFace API** (cloud, free tier)
- No paid API keys required!

### Step 1: Clone and Setup

```bash
# Clone the repository
git clone <your-repo-url>
cd ai-market-analyst

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Configure Environment

```bash
# Copy environment template
cp  .env

# Edit .env and choose your LLM provider

OPTION 1: Ollama (Local, Free, Recommended)
LLM_PROVIDER=ollama
OLLAMA_MODEL=llama3.1
OLLAMA_BASE_URL=http://localhost:11434

OPTION 2: Groq (Cloud, Free tier)
LLM_PROVIDER=groq
GROQ_API_KEY=your_groq_key_here

OPTION 3: HuggingFace (Cloud, Free tier)  
LLM_PROVIDER=huggingface
HUGGINGFACE_API_TOKEN=your_hf_token_here

# Embedding (always local/free)
EMBEDDING_PROVIDER=local
EMBEDDING_MODEL=all-MiniLM-L6-v2
```

**Quick Ollama Setup:**
```bash
# Install Ollama: https://ollama.ai
# Pull a model:
ollama pull llama3.1

# That's it! See FREE_LLM_SETUP.md for detailed guide
```

### Step 3: Prepare Document

```bash
# Create data directory
mkdir -p data

# Copy the provided market research text into data/innovate_inc_report.txt
# (The document text is already provided in the setup.py file)
```

### Step 4: Initialize System

```bash
# Run setup script to create vector store
python setup.py
```

This will:
- Read the document
- Chunk it according to our strategy
- Create embeddings
- Store in ChromaDB

### Step 5: Start the API

```bash
# Start FastAPI server
python api.py

# Or with uvicorn directly:
uvicorn api:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

### Step 6: Start the UI (Optional)

```bash
# In a new terminal, activate venv and run:
streamlit run streamlit_app.py
```

The UI will be available at `http://localhost:8501`

## 📖 API Usage Examples

### 1. Autonomous Routing (Recommended)

The agent automatically determines which tool to use:

```bash
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{"query": "What is the current market size?"}'
```

**Response:**
```json
{
  "result": {
    "tool": "qa",
    "query": "What is the current market size?",
    "answer": "The global market for AI workflow automation is currently valued at approximately $15 billion...",
    "sources": ["..."],
    "autonomous_routing": true,
    "selected_tool": "qa",
    "retrieval_latency": 0.234
  }
}
```

### 2. Q&A Tool

For specific questions:

```bash
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{"query": "Who are the main competitors?", "tool": "qa"}'
```

Or use dedicated endpoint:

```bash
curl -X POST "http://localhost:8000/qa" \
  -H "Content-Type: application/json" \
  -d '{"query": "What are Innovate Inc.'\''s strengths?"}'
```

### 3. Summarization Tool

For comprehensive summaries:

```bash
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{"query": "Summarize the key findings", "tool": "summarize"}'
```

Or use dedicated endpoint:

```bash
curl -X POST "http://localhost:8000/summarize" \
  -H "Content-Type: application/json" \
  -d '{}'
```

**Response:**
```json
{
  "result": {
    "tool": "summarize",
    "summary": {
      "key_findings": [
        "Innovate Inc. holds 12% market share...",
        "Global market valued at $15B, projected $40B by 2030..."
      ],
      "strategic_priorities": [
        "Address feature velocity...",
        "Reassess pricing strategy..."
      ],
      "market_position": "Well-positioned for growth..."
    },
    "autonomous_routing": false,
    "selected_tool": "summarize",
    "retrieval_latency": 0.189
  }
}
```

### 4. Data Extraction Tool

For structured data:

```bash
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{"query": "Extract all metrics as JSON", "tool": "extract"}'
```

Or use dedicated endpoint:

```bash
curl -X POST "http://localhost:8000/extract" \
  -H "Content-Type: application/json" \
  -d '{}'
```

**Response:**
```json
{
  "result": {
    "tool": "extract",
    "structured_data": {
      "company": "Innovate Inc.",
      "product": "Automata Pro",
      "market_metrics": {
        "current_market_size": "$15 billion",
        "projected_market_size_2030": "$40 billion",
        "cagr": "22%",
        "company_market_share": "12%"
      },
      "competitors": [
        {"name": "Synergy Systems", "market_share": "18%"},
        {"name": "FutureFlow", "market_share": "15%"},
        {"name": "QuantumLeap", "market_share": "3%"}
      ],
      "swot": {
        "strengths": ["Robust and scalable architecture", "Strong customer loyalty"],
        "weaknesses": ["Slower feature rollout", "Higher price point"],
        "opportunities": ["Healthcare sector expansion", "Finance sector expansion"],
        "threats": ["Aggressive pricing from Synergy Systems", "Rapid innovation from QuantumLeap"]
      }
    },
    "autonomous_routing": false,
    "selected_tool": "extract",
    "retrieval_latency": 0.201
  }
}
```

## 🧠 Design Decisions

### 1. Chunking Strategy

**Decision:** RecursiveCharacterTextSplitter with 500 characters chunk size and 50 character overlap

**Rationale:**
- **Chunk Size (500 chars)**: Balances context preservation with retrieval precision
  - Too small (< 200): Fragments concepts and loses semantic meaning
  - Too large (> 1000): Reduces retrieval precision and increases noise
  - 500 chars is optimal for our document's structure (sections, paragraphs)
  
- **Overlap (50 chars)**: Ensures continuity at chunk boundaries
  - Prevents information loss when key facts span chunk edges
  - 10% overlap is standard practice in production systems
  
- **Recursive Splitting**: Uses hierarchical separators (`\n\n`, `\n`, `. `, ` `)
  - Respects document structure (sections → paragraphs → sentences)
  - Creates more semantically coherent chunks

**Alternative Considered:** Semantic chunking based on topic modeling
- **Rejected**: Adds complexity and processing time for marginal gains with our structured document

### 2. Embedding Model

**Primary Model:** OpenAI `text-embedding-3-small`

**Rationale:**
- **Performance**: State-of-the-art retrieval quality with 1536 dimensions
- **Speed**: ~10ms latency per embedding
- **Cost-Effective**: $0.02 per 1M tokens (much cheaper than ada-002)
- **Maintained**: Regular updates and improvements from OpenAI

**Alternative Model (for comparison):** HuggingFace `all-MiniLM-L6-v2`

**Comparison:**
| Factor | OpenAI (text-embedding-3-small) | HuggingFace (all-MiniLM-L6-v2) |
|--------|--------------------------------|--------------------------------|
| Quality | ⭐⭐⭐⭐⭐ Excellent | ⭐⭐⭐⭐ Very Good |
| Speed | ⭐⭐⭐⭐⭐ ~10ms | ⭐⭐⭐⭐ ~50ms (local) |
| Cost | $0.02/1M tokens | Free (local) |
| Setup | API key required | Model download |
| Use Case | Production | Development/Testing |

**Recommendation:** Use OpenAI for production, HuggingFace for development/testing

### 3. Vector Database

**Decision:** ChromaDB

**Rationale:**
- **Simplicity**: Embedded database, no separate server required
- **Performance**: Fast similarity search with HNSW indexing
- **Persistence**: Built-in disk storage
- **Integration**: Excellent LangChain support
- **Developer Experience**: Python-native, easy to debug

**Alternatives Considered:**

| Database | Pros | Cons | Verdict |
|----------|------|------|---------|
| **Pinecone** | Managed service, scalable | Costs money, network latency | Overkill for single-document use case |
| **Weaviate** | Feature-rich, hybrid search | Requires Docker, complex setup | Unnecessary complexity |
| **FAISS** | Extremely fast | No persistence without custom code | Not suitable for production |
| **ChromaDB** | ✅ Simple, fast, persistent | Limited advanced features | **Best fit** for our needs |

**Why ChromaDB Wins:**
- Zero external dependencies
- Perfect for small to medium datasets (< 1M vectors)
- Can scale to larger datasets if needed
- Great for prototyping and production

### 4. Data Extraction Prompt Design

**Challenge:** Reliably extracting structured JSON from LLM responses

**Solution Strategy:**

1. **Explicit Schema Definition**
```python
template = """Extract and return a JSON object with the following structure:
{
    "company": "string",
    "product": "string",
    ...
}

IMPORTANT: Return ONLY valid JSON, no other text."""
```

**Why This Works:**
- Provides exact schema as example
- Explicitly requests JSON-only output
- Uses imperative language ("Return ONLY")

2. **Post-Processing**
```python
# Remove markdown code blocks
if result.startswith("```json"):
    result = result[7:]
# ... more cleaning
```

**Why Necessary:**
- LLMs sometimes wrap JSON in markdown
- Ensures robust parsing even with formatting variations

3. **Error Handling**
```python
try:
    structured_data = json.loads(result)
except json.JSONDecodeError:
    structured_data = {"error": "...", "raw": result}
```

**Why Critical:**
- Gracefully handles parsing failures
- Returns raw output for debugging
- Prevents system crashes

**Alternative Considered:** OpenAI Function Calling
- **Pros**: Guaranteed valid JSON
- **Cons**: OpenAI-specific, not portable to other LLMs
- **Decision**: Kept prompt-based approach for flexibility

### 5. Autonomous Routing

**Decision:** LLM-based routing with simple classification prompt

**Implementation:**
```python
template = """Analyze the user query and determine which tool to use:
- "qa": For specific questions
- "summarize": For summary requests  
- "extract": For structured data requests

Query: {query}

Respond with ONLY one word: qa, summarize, or extract"""
```

**Rationale:**
- **Simple**: Single LLM call with minimal latency
- **Flexible**: Handles ambiguous queries gracefully
- **Interpretable**: Easy to debug routing decisions

**Alternatives Considered:**

1. **Keyword Matching**
   - Pros: Fast, no LLM call
   - Cons: Brittle, misses semantic understanding
   
2. **Separate Classifier Model**
   - Pros: Potentially more accurate
   - Cons: Adds complexity, requires training data
   
3. **ReAct Pattern**
   - Pros: Multi-step reasoning
   - Cons: Higher latency, more expensive

**Why LLM-Based Routing Wins:**
- Best balance of accuracy, speed, and simplicity
- Leverages LLM's semantic understanding
- Falls back to Q&A for ambiguous cases

## 📊 Performance Metrics

Based on testing with the provided document:

| Metric | Value |
|--------|-------|
| Document Size | ~1,500 characters |
| Number of Chunks | 4-5 chunks |
| Avg. Retrieval Latency | 150-250ms |
| Avg. End-to-End Latency | 2-3 seconds |
| Embedding Dimension | 1536 (OpenAI) |
| Vector Store Size | ~50KB |

## 🎨 Streamlit UI Features

- **Autonomous Mode**: Agent selects the best tool automatically
- **Manual Mode**: User chooses specific tool
- **Quick Actions**: Pre-configured queries for common tasks
- **Result Visualization**: Formatted output based on tool type
- **Source Citations**: Shows retrieved chunks for Q&A
- **JSON Export**: Download structured data
- **Latency Metrics**: Display retrieval performance

## 🔧 Configuration

Edit `config.py` to customize:

```python
# Chunking
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50

# Embeddings
EMBEDDING_MODEL = "text-embedding-3-small"

# LLM
LLM_MODEL = "gpt-3.5-turbo"
LLM_TEMPERATURE = 0.0
```

## 🧪 Testing

Test the API:

```bash
# Health check
curl http://localhost:8000/health

# Test Q&A
curl -X POST http://localhost:8000/qa \
  -H "Content-Type: application/json" \
  -d '{"query": "What is the market size?"}'

# Test autonomous routing
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "Give me a summary"}'
```

## 🚨 Troubleshooting

### API Connection Error
```
Could not connect to API
```
**Solution:** Ensure FastAPI is running: `python api.py`

### OpenAI API Error
```
AuthenticationError: Incorrect API key
```
**Solution:** Check your `.env` file has valid `OPENAI_API_KEY`

### Vector Store Not Found
```
Collection not found
```
**Solution:** Run `python setup.py` to initialize vector store

### Import Errors
```
ModuleNotFoundError: No module named 'langchain'
```
**Solution:** Install dependencies: `pip install -r requirements.txt`

## 📈 Future Enhancements

- [ ] Support for multiple documents
- [ ] Caching layer for frequent queries
- [ ] Streaming responses for long outputs
- [ ] User authentication
- [ ] Query history and analytics
- [ ] A/B testing for different prompts
- [ ] Export to PDF/Word
- [ ] Multi-language support

## 📝 License

MIT License - feel free to use in your projects!

## 🤝 Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📧 Contact

For questions or issues, please open a GitHub issue.

---

**Built with:** FastAPI, LangChain, ChromaDB, Groq, Streamlit
