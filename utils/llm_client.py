import os
from typing import Optional
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass



class LLMClientWrapper:
    """
    Unified client supporting OpenRouter and Groq LLM API integrations
    with automatic provider selection and resilient fallback.
    """
    def __init__(self):
        self.groq_api_key = os.getenv("GROQ_API_KEY", "")
        self.openrouter_api_key = os.getenv("OPENROUTER_API_KEY", "")
        
        self.groq_model = "llama-3.1-8b-instant"
        self.openrouter_model = "meta-llama/llama-3.3-70b-instruct"

    def set_keys(self, groq_key: str = "", openrouter_key: str = ""):
        if groq_key:
            self.groq_api_key = groq_key
        if openrouter_key:
            self.openrouter_api_key = openrouter_key

    def call_groq(self, prompt: str, system_prompt: str = "You are an expert AI agent.") -> Optional[str]:
        """Fast low-latency completion using Groq."""
        if not self.groq_api_key:
            return None
        try:
            from groq import Groq
            client = Groq(api_key=self.groq_api_key)
            completion = client.chat.completions.create(
                model=self.groq_model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.2,
                max_tokens=500,
            )
            return completion.choices[0].message.content
        except Exception as e:
            print(f"[LLM Client] Groq API call error: {e}")
            return None

    def call_openrouter(self, prompt: str, system_prompt: str = "You are a deep reasoning AI assistant.") -> Optional[str]:
        """Deep reasoning completion using OpenRouter API."""
        if not self.openrouter_api_key:
            return None
        try:
            from openai import OpenAI
            client = OpenAI(
                base_url="https://openrouter.ai/api/v1",
                api_key=self.openrouter_api_key,
            )
            completion = client.chat.completions.create(
                model=self.openrouter_model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.4,
                max_tokens=1000,
            )
            return completion.choices[0].message.content
        except Exception as e:
            print(f"[LLM Client] OpenRouter API call error: {e}")
            return None

    def generate(self, prompt: str, system_prompt: str, preferred_provider: str = "groq") -> tuple[str, str]:
        """
        Generates completion using specified provider (Groq or OpenRouter).
        Returns tuple: (response_text, provider_name_used).
        """
        response = None
        used_provider = "Fallback Heuristic Engine"

        if preferred_provider == "groq" and self.groq_api_key:
            response = self.call_groq(prompt, system_prompt)
            if response:
                used_provider = f"Groq ({self.groq_model})"

        if not response and self.openrouter_api_key:
            response = self.call_openrouter(prompt, system_prompt)
            if response:
                used_provider = f"OpenRouter ({self.openrouter_model})"

        if not response and self.groq_api_key:
            response = self.call_groq(prompt, system_prompt)
            if response:
                used_provider = f"Groq ({self.groq_model})"

        if not response:
            # Domain-grounded fallback response when API keys are absent
            response = self._rule_based_fallback(prompt)

        return response, used_provider

    def _rule_based_fallback(self, prompt: str) -> str:
        """Intelligent fallback generator synthesizing grounded answer from prompt context."""
        prompt_lower = prompt.lower()

        # Extract RAG context from prompt if present
        context_chunk = ""
        if "context" in prompt_lower or "source" in prompt_lower:
            lines = prompt.split("\n")
            context_lines = [l for l in lines if "---" not in l and "System:" not in l and "User:" not in l]
            raw_chunk = "\n".join(context_lines[:15])
            
            # Convert raw `#` and `##` headings to bold text to avoid massive font sizes
            clean_lines = []
            for line in raw_chunk.split("\n"):
                line_strip = line.strip()
                if line_strip.startswith("#"):
                    header_text = line_strip.lstrip("#").strip()
                    clean_lines.append(f"**{header_text}**")
                else:
                    clean_lines.append(line)
            context_chunk = "\n".join(clean_lines)


        if "disease" in prompt_lower or "yellow" in prompt_lower or "spot" in prompt_lower or "rot" in prompt_lower:
            return f"### 🦠 Plant Pathology & Diagnostic Assessment\n\nBased on agronomic knowledge base guidelines:\n\n{context_chunk if context_chunk else 'The symptoms described indicate potential fungal or bacterial infection or environmental root distress.'}\n\n**Recommended Care Actions:**\n1. Inspect under-side of leaves for fungal spores or vector insects (thrips/whiteflies).\n2. Ensure proper soil drainage and avoid overhead sprinkler watering.\n3. Apply targeted organic treatment (e.g. Neem oil spray 5mL/L) or copper-based fungicide if leaf spots persist."

        if "water" in prompt_lower or "sunlight" in prompt_lower:
            return f"### 💧 Watering & Lighting Advisory\n\n{context_chunk if context_chunk else 'For optimal plant growth, lighting and soil moisture must be balanced.'}\n\n**Recommended Guidance:**\n1. Perform finger soil moisture test before watering.\n2. Ensure pots have functional drainage holes.\n3. Provide bright indirect light for most foliage plants."

        return f"### 🌿 Plant Care Recommendation\n\n{context_chunk if context_chunk else 'Here are general agronomy guidelines for your query.'}\n\n**Actionable Advice:**\n- Maintain balanced NPK soil nutrients.\n- Inspect plants weekly for pests or leaf chlorosis.\n- Keep foliage dry during irrigation."
