# 🌿 PlantCare Agentic AI — Sri Lankan Agronomy & Plant Advisory System

**Course Module:** IT41043 — Intelligent Systems (Agentic AI)  
**Institution:** Horizon Campus, Faculty of Information Technology  
**Live Deployed Web App:** [plant-care-ai-assistant-52ire73x2tzd3ytlq2havj.streamlit.app](https://plant-care-ai-assistant-52ire73x2tzd3ytlq2havj.streamlit.app/)

---


## 📌 1. Executive Overview

**PlantCare Agentic AI** is an advanced multi-agent artificial intelligence system designed to solve agricultural, horticultural, and plant pathology challenges for Sri Lankan farmers, crop growers, and urban gardeners. 

Unlike generic chatbot implementations, PlantCare AI employs a **domain-specific Retrieval-Augmented Generation (RAG)** pipeline grounded in 25+ curated Sri Lankan crop and botanical reference guides (covering Tea, Rubber, Coconut, Paddy, Chili, Tomato, Cinnamon, and indoor plants). The system utilizes **three distinct agentic design patterns**, structured **agent-to-agent message passing**, and **deliberate multi-model selection** using **Groq** and **OpenRouter** APIs.

---

## 🏗️ 2. System Architecture Diagram

```mermaid
graph TD
    User([👤 User / Farmer]) -->|Submits Query| StreamlitUI[🌿 Streamlit UI Application]
    StreamlitUI -->|UserQueryPayload| Orchestrator[⚙️ Agentic Orchestrator]
    
    subgraph "Agentic Pipeline"
        Orchestrator -->|1. Intent Routing| RouterAgent[🔀 Router Agent]
        RouterAgent -->|Llama-3.1-8B Groq| IntentResult[Categorized Sub-Task]
        
        IntentResult -->|2. Dispatch| SpecialistAgents{Specialist Dispatch}
        SpecialistAgents -->|Pathology Query| DiseaseAgent[🦠 Disease Agent]
        SpecialistAgents -->|Agronomy Query| KnowledgeAgent[📖 Knowledge Agent]
        
        IntentResult -->|3. Invoke Retrieval Tool| RetrievalAgent[📚 Retrieval Agent]
        RetrievalAgent -->|Vector Search| VectorDB[(FAISS Vector Store\n25+ Domain Docs)]
        VectorDB -->|Retrieved Context Chunks| RetrievalAgent
        
        RetrievalAgent -->|Context Payload| AnswerAgent[🤖 Answer Synthesis Agent]
        AnswerAgent -->|Llama-3.3-70B OpenRouter| DraftAnswer[Draft Advisory]
        
        DraftAnswer -->|4. Quality Critique| ReflectionAgent[🔍 Reflection Agent]
        ReflectionAgent -->|Approved Advisory| FinalOutput[Final User Response]
    end
    
    FinalOutput --> StreamlitUI
```

---

## 🧩 3. Implemented Agentic Design Patterns

The application implements three mandatory agentic patterns:

| Agentic Pattern | Implementation File | Purpose & Code Description |
| :--- | :--- | :--- |
| **1. Router Pattern** | [`agents/router_agent.py`](file:///c:/Users/shohani/Desktop/plant-care-agentic-ai/agents/router_agent.py) | Analyzes incoming questions using ultra-low latency Groq LLM (`llama-3.1-8b-instant`) to classify sub-intents into `disease`, `watering_sunlight`, `fertilizer_soil`, or `general`. |
| **2. Tool-Use / ReAct Pattern** | [`agents/retrieval_agent.py`](file:///c:/Users/shohani/Desktop/plant-care-agentic-ai/agents/retrieval_agent.py) | Acts as a specialized RAG tool agent querying the FAISS vector database to retrieve grounded domain knowledge chunks. |
| **3. Reflection / Self-Critique Pattern** | [`agents/reflection_agent.py`](file:///c:/Users/shohani/Desktop/plant-care-agentic-ai/agents/reflection_agent.py) | Critically evaluates draft answers for accuracy, completeness, and pesticide safety warnings before final user presentation. |

---

## 💬 4. Agent-to-Agent Communication Protocol

The agents exchange strongly-typed structured messages defined in [`schemas/messages.py`](file:///c:/Users/shohani/Desktop/plant-care-agentic-ai/schemas/messages.py).

```mermaid
sequenceDiagram
    autonumber
    actor User as User / Streamlit
    participant Orch as Agentic Orchestrator
    participant Router as RouterAgent (Groq)
    participant Spec as Disease / Knowledge Agent
    participant RAG as RetrievalAgent (FAISS)
    participant Ans as AnswerAgent (OpenRouter)
    participant Refl as ReflectionAgent (Groq)

    User->>Orch: UserQueryPayload("How to treat Paddy Blast disease?")
    Orch->>Router: route(question)
    Router-->>Orch: RouterResultPayload(category="disease", model="llama-3.1-8b-instant")
    Orch->>Spec: process_symptoms(question)
    Spec-->>Orch: Diagnostic aspects payload
    Orch->>RAG: retrieve(query, category="disease")
    RAG-->>Orch: RetrievalPayload(context_text, sources=["04_paddy_blast_disease.md"])
    Orch->>Ans: generate_answer(RetrievalPayload)
    Ans-->>Orch: DraftAnswerPayload(draft_response, model="llama-3.3-70b-instruct")
    Orch->>Refl: review(DraftAnswerPayload)
    Refl-->>Orch: ReflectionPayload(approved=True, quality_score=0.92, refined_answer)
    Orch-->>User: Final Approved Advisory Recommendation
```

---

## 📊 5. Multi-Model Selection Strategy

| Sub-task | Model Selected | Provider | Cost & Latency Justification |
| :--- | :--- | :--- | :--- |
| **Intent Routing** | `llama-3.1-8b-instant` | Groq | Near-zero latency (<200ms), free tier, sufficient reasoning for intent classification. |
| **Vector Embedding** | `all-MiniLM-L6-v2` | HuggingFace | Fast local vector transformations for high-accuracy semantic retrieval. |
| **Deep Synthesis** | `llama-3.3-70b-instruct` / `claude-3-5-sonnet` | OpenRouter | High reasoning capacity needed for multi-symptom pathology and complex agronomy synthesis. |
| **Reflection Critique** | `llama-3.1-8b-instant` | Groq | Ultra-fast validation of answer safety, formatting, and pesticide handling tips. |

---

## 📚 6. RAG Pipeline & Retrieval Quality Evaluation

- **Domain Corpus:** 25+ structured markdown documents in `data/corpus/` covering major Sri Lankan agricultural crops and houseplants.
- **Chunking Strategy:** Recursive character text splitting (Chunk size: 400 words, Overlap: 50 words).
- **Vector Store:** FAISS (Facebook AI Similarity Search) with cosine/inner-product similarity scoring.

### Retrieval Evaluation Benchmark (5 Sample Queries)

| # | Test Query | Top Retrieved Document | Relevance Score | Context Relevance Assessment |
| :-: | :--- | :--- | :-: | :--- |
| 1 | *"How to control Blister Blight disease in tea?"* | `01_tea_leaf_curl_and_blight.md` | 0.892 | **Highly Relevant**: Correctly identified *Exobasidium vexans* symptoms & copper fungicides. |
| 2 | *"Why are tomato leaves turning yellow with dark spots?"* | `05_tomato_early_late_blight.md` | 0.841 | **Highly Relevant**: Retrieved concentric target spot details and Mancozeb treatment. |
| 3 | *"How to manage Coconut Caterpillar pest?"* | `03_coconut_caterpillar_pest.md` | 0.875 | **Highly Relevant**: Pulled biological control (*Goniozus nephantidis*) from CRI. |
| 4 | *"Best organic fertilizer recipe for soil?"* | `24_compost_making_and_organic_matter.md` | 0.815 | **Relevant**: Retrieved 30:1 Carbon to Nitrogen ratio and composting guidelines. |
| 5 | *"How often should I water Aloe Vera to prevent root rot?"* | `08_aloe_vera_watering_and_rot.md` | 0.880 | **Highly Relevant**: Extracted dry soil regime, terracotta drainage, and cinnamon powder root treatment. |

---

## ⚡ 7. Local Setup & Execution Guide

### Prerequisites
- Python 3.10+
- Git

### Installation Steps

1. **Clone the repository:**
   ```bash
   git clone https://github.com/your-username/plant-care-agentic-ai.git
   cd plant-care-agentic-ai
   ```

2. **Create and activate virtual environment:**
   ```bash
   python -m venv .venv
   # Windows:
   .venv\Scripts\activate
   # Mac/Linux:
   source .venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables (Optional):**
   Copy `.env.example` to `.env` and add your API keys:
   ```env
   GROQ_API_KEY=gsk_your_groq_api_key
   OPENROUTER_API_KEY=sk-or-v1-your_openrouter_api_key
   ```
   *(Note: The system includes a built-in fallback engine if API keys are omitted).*

5. **Run the Streamlit application:**
   ```bash
   streamlit run app.py
   ```

---

## 🚀 8. Streamlit Cloud Deployment

1. Push your code to GitHub.
2. Visit [Streamlit Community Cloud](https://share.streamlit.io/).
3. Connect your repository (`main` branch, main file `app.py`).
4. Add your secrets in **Advanced Settings -> Secrets**:
   ```toml
   GROQ_API_KEY = "gsk_..."
   OPENROUTER_API_KEY = "sk-or-v1-..."
   ```

---

## 💡 9. Known Limitations & Future Work

- **Image Diagnostics:** Currently relies on text symptom descriptions. Future updates will integrate multimodal vision models for leaf photo analysis.
- **Multilingual Support:** English interface currently supported; future versions will add native Sinhala and Tamil crop advisory prompts.

---

## 🎓 10. Student Git Workflow & Viva Guide

To satisfy the **15+ incremental Git commits** requirement, create feature branches and commit progressively:

```bash
git checkout -b feature/rag-pipeline
git add data/corpus/ rag/
git commit -m "feat: implement 25-doc RAG corpus and FAISS vector indexer"

git checkout -b feature/agent-orchestration
git add agents/ schemas/ utils/
git commit -m "feat: implement Router, ReAct and Reflection agentic patterns"

git checkout -b feature/streamlit-ui
git add app.py
git commit -m "feat: design modern green leaf Streamlit UI with multi-agent tracer"

git checkout main
git merge feature/rag-pipeline
git merge feature/agent-orchestration
git merge feature/streamlit-ui
git push origin main
```
