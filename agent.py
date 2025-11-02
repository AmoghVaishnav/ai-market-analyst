"""
AI Market Analyst Agent with autonomous routing capabilities.
Supports multiple LLM providers: Ollama, Groq, HuggingFace.
"""
from typing import Dict, Any, List
from langchain_core.prompts import PromptTemplate
from langchain_classic.chains import LLMChain
import json
import config


class MarketAnalystAgent:
    """Agent that autonomously routes queries to appropriate tools."""
    
    def __init__(self, vectorstore):
        self.vectorstore = vectorstore
        self.llm = self._get_llm()
        
        # Routing prompt
        self.router_prompt = PromptTemplate(
            input_variables=["query"],
            template="""You are a routing agent. Analyze the user query and determine which tool to use:
            - "qa": For specific questions about the document content
            - "summarize": For requests to summarize or provide key findings
            - "extract": For requests to extract structured data or specific metrics

Query: {query}

Respond with ONLY one word: qa, summarize, or extract"""
        )
        
        # Q&A prompt
        self.qa_prompt = PromptTemplate(
            input_variables=["context", "question"],
            template="""Use the following context to answer the question. Be specific and cite relevant information.

Context:
{context}

Question: {question}

Answer:"""
        )
        
        # Summarization prompt
        self.summary_prompt = PromptTemplate(
            input_variables=["context"],
            template="""Provide a comprehensive summary of the market research report with the following structure:

Context:
{context}

Provide a JSON response with:
- key_findings: List of main findings (array)
- strategic_priorities: List of strategic recommendations (array)
- market_position: Overall market position assessment (string)

Return ONLY valid JSON, no other text.

JSON Response:"""
        )
        
        # Extraction prompt
        self.extract_prompt = PromptTemplate(
            input_variables=["context"],
            template="""Extract structured data from the market research report.

Context:
{context}

Extract and return a JSON object with the following structure:
{{
    "company": "string",
    "product": "string",
    "market_metrics": {{
        "current_market_size": "string",
        "projected_market_size_2030": "string",
        "cagr": "string",
        "company_market_share": "string"
    }},
    "competitors": [
        {{"name": "string", "market_share": "string"}}
    ],
    "swot": {{
        "strengths": ["string"],
        "weaknesses": ["string"],
        "opportunities": ["string"],
        "threats": ["string"]
    }}
}}

IMPORTANT: Return ONLY valid JSON, no other text.

JSON Response:"""
        )
    
    def _get_llm(self):
        """Initialize LLM based on configured provider."""
        provider = config.LLM_PROVIDER
        
        if provider == "ollama":
            from langchain_community.llms import Ollama
            print(f"Using Ollama with model: {config.OLLAMA_MODEL}")
            return Ollama(
                model=config.OLLAMA_MODEL,
                base_url=config.OLLAMA_BASE_URL,
                temperature=config.LLM_TEMPERATURE
            )
        
        elif provider == "groq":
            from langchain_groq import ChatGroq
            print(f"Using Groq with model: {config.GROQ_MODEL}")
            return ChatGroq(
                groq_api_key=config.GROQ_API_KEY,
                model_name=config.GROQ_MODEL,
                temperature=config.LLM_TEMPERATURE
            )
        
        elif provider == "huggingface":
            from langchain_huggingface import HuggingFaceEndpoint
            #from langchain_community.llms import HuggingFaceEndpoint
            print(f"Using HuggingFace with model: {config.HUGGINGFACE_MODEL}")
            return HuggingFaceEndpoint(
                repo_id=config.HUGGINGFACE_MODEL,
                huggingfacehub_api_token=config.HUGGINGFACE_API_TOKEN,
                temperature=config.LLM_TEMPERATURE,
                max_new_tokens=512
            )
        
        else:
            raise ValueError(f"Unknown LLM provider: {provider}")
    
    def route_query(self, query: str) -> str:
        """Autonomously determine which tool to use."""
        try:
            chain = LLMChain(llm=self.llm, prompt=self.router_prompt)
            result = chain.run(query=query).strip().lower()
            
            # Clean up response - LLMs might add extra text
            if "qa" in result:
                return "qa"
            elif "summarize" in result:
                return "summarize"
            elif "extract" in result:
                return "extract"
            
            # Default fallback
            return "qa"
        except Exception as e:
            print(f"Routing error: {type(e).__name__} - {e}")

            return "qa"  # Safe fallback
    
    def perform_qa(self, query: str) -> Dict[str, Any]:
        """Perform question-answering using retrieved context."""
        # Retrieve relevant documents
        docs, latency = self.vectorstore.search(self.vectorstore.vectorstore, query, k=3)
        context = "\n\n".join([doc.page_content for doc in docs])
        
        # Generate answer
        chain = LLMChain(llm=self.llm, prompt=self.qa_prompt)
        answer = chain.run(context=context, question=query)
        
        return {
            "tool": "qa",
            "query": query,
            "answer": answer.strip(),
            "sources": [doc.page_content[:100] + "..." for doc in docs],
            "retrieval_latency": latency
        }
    
    def perform_summarization(self) -> Dict[str, Any]:
        """Generate comprehensive summary of the document."""
        # Retrieve all relevant context
        docs, latency = self.vectorstore.search(
            self.vectorstore.vectorstore, 
            "market research summary key findings", 
            k=5
        )
        context = "\n\n".join([doc.page_content for doc in docs])
        
        # Generate summary
        chain = LLMChain(llm=self.llm, prompt=self.summary_prompt)
        result = chain.run(context=context)
        
        # Clean and parse result
        result = self._clean_json_response(result)
        
        try:
            summary_data = json.loads(result)
        except json.JSONDecodeError:
            # Fallback if JSON parsing fails
            summary_data = {
                "key_findings": ["Unable to parse structured summary"],
                "raw_summary": result
            }
        
        return {
            "tool": "summarize",
            "summary": summary_data,
            "retrieval_latency": latency
        }
    
    def perform_extraction(self) -> Dict[str, Any]:
        """Extract structured data from the document."""
        # Retrieve all relevant context
        docs, latency = self.vectorstore.search(
            self.vectorstore.vectorstore,
            "company metrics market share SWOT competitors",
            k=5
        )
        context = "\n\n".join([doc.page_content for doc in docs])
        
        # Extract structured data
        chain = LLMChain(llm=self.llm, prompt=self.extract_prompt)
        result = chain.run(context=context)
        
        # Clean and parse result
        result = self._clean_json_response(result)
        
        try:
            structured_data = json.loads(result)
        except json.JSONDecodeError as e:
            structured_data = {
                "error": f"Failed to parse JSON: {str(e)}", 
                "raw": result
            }
        
        return {
            "tool": "extract",
            "structured_data": structured_data,
            "retrieval_latency": latency
        }
    
    def _clean_json_response(self, result: str) -> str:
        """Clean LLM response to extract valid JSON."""
        result = result.strip()
        
        # Remove markdown code blocks
        if "```json" in result:
            result = result.split("```json")[1].split("```")[0]
        elif "```" in result:
            result = result.split("```")[1].split("```")[0]
        
        # Remove common prefixes
        prefixes = ["json", "JSON", "Here is", "Here's"]
        for prefix in prefixes:
            if result.startswith(prefix):
                result = result[len(prefix):].strip()
                if result.startswith(":"):
                    result = result[1:].strip()
        
        # Find JSON object
        if "{" in result and "}" in result:
            start = result.index("{")
            end = result.rindex("}") + 1
            result = result[start:end]
        
        return result.strip()
    
    def process_query(self, query: str, tool: str = None) -> Dict[str, Any]:
        """
        Process query with autonomous routing or specified tool.
        
        Args:
            query: User query
            tool: Optional tool specification ("qa", "summarize", "extract")
                 If None, agent autonomously routes the query
        """
        # Determine tool to use
        if tool is None:
            tool = self.route_query(query)
            routed = True
        else:
            routed = False
        
        # Execute appropriate tool
        try:
            if tool == "qa":
                result = self.perform_qa(query)
            elif tool == "summarize":
                result = self.perform_summarization()
            elif tool == "extract":
                result = self.perform_extraction()
            else:
                return {"error": f"Unknown tool: {tool}"}
            
            result["autonomous_routing"] = routed
            result["selected_tool"] = tool
            
            return result
        except Exception as e:
            return {
                "error": str(e),
                "tool": tool,
                "autonomous_routing": routed
            }
