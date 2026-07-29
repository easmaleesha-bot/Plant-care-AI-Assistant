import streamlit as st
import os
from agents.orchestrator import AgenticOrchestrator
from utils.llm_client import LLMClientWrapper

# Streamlit Page Configuration
st.set_page_config(
    page_title="PlantCare AI — Agentic Advisory System",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling (CSS)
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: linear-gradient(135deg, #f0fdf4 0%, #e8f5e9 50%, #dcfce7 100%);
}

.main-title {
    text-align: center;
    color: #14532d;
    font-size: 2.8rem;
    font-weight: 700;
    margin-bottom: 0.2rem;
}

.sub-title {
    text-align: center;
    color: #374151;
    font-size: 1.1rem;
    margin-bottom: 1.8rem;
}

.badge-tag {
    background-color: #22c55e;
    color: white;
    padding: 4px 12px;
    border-radius: 20px;
    font-size: 0.85rem;
    font-weight: 600;
}

.agent-card {
    background: white;
    padding: 16px;
    border-radius: 12px;
    border-left: 5px solid #16a34a;
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
    margin-bottom: 12px;
}

div.stButton > button {
    width: 100%;
    background: #16a34a;
    color: white;
    border: none;
    border-radius: 10px;
    height: 48px;
    font-size: 1rem;
    font-weight: 600;
    transition: all 0.2s ease-in-out;
}

/* Style headers and text in markdown output to be smaller and highly readable */
div[data-testid="stMarkdownContainer"] h1 {
    font-size: 1.6rem !important;
    color: #14532d !important;
    margin-top: 1rem !important;
    margin-bottom: 0.5rem !important;
}
div[data-testid="stMarkdownContainer"] h2 {
    font-size: 1.3rem !important;
    color: #166534 !important;
    margin-top: 0.8rem !important;
    margin-bottom: 0.4rem !important;
}
div[data-testid="stMarkdownContainer"] h3 {
    font-size: 1.15rem !important;
    color: #1e3a1e !important;
    margin-top: 0.6rem !important;
    margin-bottom: 0.3rem !important;
}
div[data-testid="stMarkdownContainer"] p, div[data-testid="stMarkdownContainer"] li {
    font-size: 0.95rem !important;
    line-height: 1.5 !important;
    color: #1f2937 !important;
}
</style>
""", unsafe_allow_html=True)


# Initialize Session State
if "groq_key" not in st.session_state:
    st.session_state["groq_key"] = os.getenv("GROQ_API_KEY", "")
if "openrouter_key" not in st.session_state:
    st.session_state["openrouter_key"] = os.getenv("OPENROUTER_API_KEY", "")
if "last_result" not in st.session_state:
    st.session_state["last_result"] = None

llm_client = LLMClientWrapper()
llm_client.set_keys(st.session_state["groq_key"], st.session_state["openrouter_key"])
orchestrator = AgenticOrchestrator(llm_client)

# Sidebar Configuration
with st.sidebar:
    st.markdown("## 🌿 PlantCare Agentic AI")
    st.caption("Module IT41043 — Intelligent Systems")
    st.markdown("---")

    st.subheader("🔑 API Secrets Configuration")
    groq_input = st.text_input("Groq API Key", value=st.session_state["groq_key"], type="password", help="For fast model routing (llama-3.1-8b-instant)")
    openrouter_input = st.text_input("OpenRouter API Key", value=st.session_state["openrouter_key"], type="password", help="For deep reasoning synthesis (llama-3.3-70b / claude)")
    
    if groq_input != st.session_state["groq_key"] or openrouter_input != st.session_state["openrouter_key"]:
        st.session_state["groq_key"] = groq_input
        st.session_state["openrouter_key"] = openrouter_input
        llm_client.set_keys(groq_input, openrouter_input)
        st.success("API keys updated!")

    st.markdown("---")
    st.subheader("⚙️ RAG Vector Index")
    if st.button("🔄 Rebuild FAISS Vector Index"):
        with st.spinner("Re-indexing 25+ domain corpus files..."):
            from rag.vector_store import VectorStoreManager
            vm = VectorStoreManager()
            vm.build_or_load_index(force_rebuild=True)
            st.success("Vector store index rebuilt successfully!")

    st.markdown("---")
    st.markdown("""
    **Implemented Agentic Patterns:**
    - 🔀 **Router Pattern** (Intent Routing)
    - 🛠️ **Tool-Use / ReAct Pattern** (RAG Retriever)
    - 🔍 **Reflection Pattern** (Self-Critique & Review)
    """)

# Header Banner
st.markdown("<h1 class='main-title'>🌿 PlantCare Agentic AI System</h1>", unsafe_allow_html=True)
st.markdown("<p class='sub-title'>Domain-Specific Agri-Doctor & Botanical Advisory System grounded in Sri Lankan & Tropical Agronomy</p>", unsafe_allow_html=True)

# Quick sample question buttons
st.markdown("##### 💡 Try a Sample Query:")
col1, col2, col3, col4 = st.columns(4)
sample_query = ""
with col1:
    if st.button("☕ Tea Blister Blight"):
        sample_query = "How to control Blister Blight disease in tea plantations?"
with col2:
    if st.button("🍅 Tomato Leaf Spot"):
        sample_query = "Why are my tomato leaves turning yellow with brown spots?"
with col3:
    if st.button("🌶️ Chili Leaf Curl"):
        sample_query = "How to treat Chili Leaf Curl Virus and whiteflies?"
with col4:
    if st.button("🪴 Aloe Vera Care"):
        sample_query = "How often should I water Aloe Vera to prevent root rot?"

# User Input Area
user_question = st.text_area(
    "🔍 Ask your plant care or agricultural question:",
    value=sample_query if sample_query else "",
    placeholder="e.g. What are the symptoms and treatment for Paddy Blast disease?",
    height=100
)

submit_btn = st.button("🌱 Execute Agentic Workflow")

if submit_btn and user_question.strip():
    progress_placeholder = st.empty()
    status_container = st.container()

    def update_ui_callback(info):
        progress_placeholder.info(f"🤖 **{info['agent']}**: {info['detail']}")

    with st.spinner("Running Multi-Agent Orchestration Pipeline..."):
        result = orchestrator.run_pipeline(user_question, callback=update_ui_callback)
        st.session_state["last_result"] = result
        progress_placeholder.empty()

# Display Results if Available
if st.session_state["last_result"]:
    res = st.session_state["last_result"]

    st.markdown("---")
    tab1, tab2, tab3, tab4 = st.tabs(["🌱 AI Advisory Recommendation", "🤖 Agent-to-Agent Trace", "📚 RAG Sources", "📊 Model Selection Matrix"])

    with tab1:
        st.markdown(f"### 📋 Advisory Recommendation for Category: `{res['category'].upper()}`")
        st.markdown(res["final_answer"])

        if res["reflection_result"].critique_feedback:
            st.info(f"🔍 **Reflection Agent Review**: {res['reflection_result'].critique_feedback}")

    with tab2:
        st.markdown("### 🤖 Agent-to-Agent Execution Trace & Message Flow")
        for step in res["workflow_steps"]:
            st.markdown(f"""
            <div class='agent-card'>
                <strong>{step['agent']}</strong> — <em>{step['step']}</em><br/>
                <span style='color: #4b5563;'>{step['detail']}</span>
            </div>
            """, unsafe_allow_html=True)

    with tab3:
        st.markdown("### 📚 Retrieved Context Chunks from Vector Store")
        st.write(f"**Retrieved Sources:** `{', '.join(res['sources'])}`")
        st.text_area("RAG Raw Context Payload", value=res["retrieval_result"].context_text, height=300)

    with tab4:
        st.markdown("### 📊 Model Selection & Technical Strategy")
        st.markdown(f"""
        - **Router Agent Provider**: `{res['models_used']['router_model']}`
        - **Synthesis Agent Provider**: `{res['models_used']['synthesis_model']}`
        
        | Sub-task | Model Selected | Provider | Justification |
        | :--- | :--- | :--- | :--- |
        | **Intent Routing** | `llama-3.1-8b-instant` | Groq | Ultra-low latency (<200ms), cost-effective classification |
        | **RAG Retrieval & Vector Search** | `all-MiniLM-L6-v2` | HuggingFace / FAISS | High similarity precision over 25+ domain docs |
        | **Deep Reasoning & Synthesis** | `llama-3.3-70b-instruct` / `claude-3-5-sonnet` | OpenRouter / Groq | Complex multi-symptom diagnosis & reflection review |
        """)

st.markdown("---")
st.caption("🌿 IT41043 Agentic AI Assignment | Horizon Campus © 2026")