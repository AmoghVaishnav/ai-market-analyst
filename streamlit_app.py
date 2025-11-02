"""
Streamlit UI for AI Market Analyst agent.
"""
import streamlit as st
import requests
import json
from typing import Dict, Any

# Configuration
API_URL = "http://localhost:8000"

st.set_page_config(
    page_title="AI Market Analyst",
    page_icon="📊",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .tool-badge {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 0.25rem;
        font-weight: bold;
        font-size: 0.875rem;
    }
    .badge-qa {
        background-color: #d4edda;
        color: #155724;
    }
    .badge-summarize {
        background-color: #d1ecf1;
        color: #0c5460;
    }
    .badge-extract {
        background-color: #f8d7da;
        color: #721c24;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown('<div class="main-header">AI Market Analyst</div>', unsafe_allow_html=True)
st.markdown("---")

# Sidebar
with st.sidebar:
    st.header("Configuration")
    
    mode = st.radio(
        "Routing Mode",
        ["Autonomous", "Manual"],
        help="Choose between autonomous routing or manual tool selection"
    )
    
    if mode == "Manual":
        tool = st.selectbox(
            "Select Tool",
            ["qa", "summarize", "extract"],
            format_func=lambda x: {
                "qa": "❓ Q&A",
                "summarize": "Summarize",
                "extract": "Extract Data"
            }[x]
        )
    else:
        tool = None
    
    st.markdown("---")
    st.header("About")
    st.markdown("""
    This AI agent analyzes the Innovate Inc. market research report using:
    
    - **RAG Pipeline**: Retrieval-Augmented Generation
    - **Vector Search**: ChromaDB with embeddings
    - **LLM**: Groq Compound
    - **Autonomous Routing**: Smart tool selection
    """)
    
    st.markdown("---")
    st.header("Quick Actions")
    
    if st.button("Get Market Overview", use_container_width=True):
        st.session_state['preset_query'] = "What is the market size and growth projection?"
    
    if st.button("Competitor Analysis", use_container_width=True):
        st.session_state['preset_query'] = "Who are the main competitors?"
    
    if st.button("SWOT Analysis", use_container_width=True):
        st.session_state['preset_query'] = "What are the strengths and weaknesses?"

# Main content
col1, col2 = st.columns([2, 1])

with col1:
    st.header("Ask a Question")
    
    # Check for preset query
    default_query = st.session_state.get('preset_query', '')
    if default_query:
        query = st.text_area(
            "Enter your query:",
            value=default_query,
            height=100,
            key="query_input"
        )
        st.session_state['preset_query'] = ''  # Clear preset
    else:
        query = st.text_area(
            "Enter your query:",
            placeholder="e.g., What is the current market size for AI workflow automation?",
            height=100,
            key="query_input"
        )
    
    submit_button = st.button("Analyze", use_container_width=True, type="primary")

with col2:
    st.header("Example Queries")
    st.markdown("""
    **Q&A:**
    - What is the market size?
    - Who are the competitors?
    - What are the key strengths?
    
    **Summarize:**
    - Summarize the report
    - Give me key findings
    - What are the main insights?
    
    **Extract:**
    - Extract all metrics
    - Get structured data
    - Show me the SWOT analysis
    """)

# Process query
if submit_button and query:
    with st.spinner("Analyzing..."):
        try:
            # Prepare request
            payload = {"query": query}
            if tool:
                payload["tool"] = tool
            
            # Make API request
            response = requests.post(f"{API_URL}/query", json=payload)
            response.raise_for_status()
            
            result = response.json()["result"]
            
            # Display results
            st.markdown("---")
            st.header("Results")
            
            # Show selected tool
            selected_tool = result.get("selected_tool", "unknown")
            autonomous = result.get("autonomous_routing", False)
            
            tool_badge_class = {
                "qa": "badge-qa",
                "summarize": "badge-summarize",
                "extract": "badge-extract"
            }.get(selected_tool, "badge-qa")
            
            tool_name = {
                "qa": "❓ Q&A",
                "summarize": "Summarization",
                "extract": "Data Extraction"
            }.get(selected_tool, selected_tool)
            
            routing_text = "Autonomously Selected" if autonomous else "Manually Selected"
            
            st.markdown(f"""
            <div style="margin-bottom: 1rem;">
                <span class="tool-badge {tool_badge_class}">{tool_name}</span>
                <span style="margin-left: 0.5rem; color: #666;">{routing_text}</span>
            </div>
            """, unsafe_allow_html=True)
            
            # Display results based on tool
            if selected_tool == "qa":
                st.subheader("Answer")
                st.write(result["answer"])
                
                if "sources" in result:
                    with st.expander("Sources"):
                        for i, source in enumerate(result["sources"], 1):
                            st.markdown(f"**Source {i}:**")
                            st.text(source)
            
            elif selected_tool == "summarize":
                st.subheader("Summary")
                summary = result.get("summary", {})
                
                if "key_findings" in summary:
                    st.markdown("**Key Findings:**")
                    for finding in summary["key_findings"]:
                        st.markdown(f"- {finding}")
                
                if "strategic_priorities" in summary:
                    st.markdown("**Strategic Priorities:**")
                    for priority in summary["strategic_priorities"]:
                        st.markdown(f"- {priority}")
                
                if "market_position" in summary:
                    st.markdown("**Market Position:**")
                    st.write(summary["market_position"])
            
            elif selected_tool == "extract":
                st.subheader("Structured Data")
                structured_data = result.get("structured_data", {})
                
                # Display as formatted JSON
                st.json(structured_data)
                
                # Download button
                st.download_button(
                    label="📥 Download JSON",
                    data=json.dumps(structured_data, indent=2),
                    file_name="market_data.json",
                    mime="application/json"
                )
            
            # Show latency
            if "retrieval_latency" in result:
                st.caption(f"Retrieval latency: {result['retrieval_latency']:.3f}s")
        
        except requests.exceptions.ConnectionError:
            st.error("Could not connect to API. Make sure the FastAPI server is running on http://localhost:8000")
        except Exception as e:
            st.error(f"Error: {str(e)}")

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; font-size: 0.875rem;">
    Built by Amogh vaishnav using FastAPI, LangChain, ChromaDB, and Streamlit
</div>
""", unsafe_allow_html=True)