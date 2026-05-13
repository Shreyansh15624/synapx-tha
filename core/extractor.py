import os
import json
import requests
import instructor
from google import genai

from core.schemas import ClaimRoutingOutput

def extract_structured_data(raw_text: str, engine: str = "gemini", local_model: str = "llama3") -> ClaimRoutingOutput:
    """
    A factory function for routing the raw text to the chosen LLM of choice, for structured JSON extraction.
    """
    if engine == "gemini":
        # Primary Path: Google GenAI via Instructor for guaranteed structured output
        client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))
        instructor_client = instructor.from_genai(
            client=client,
            mode=instructor.Mode.GENAI_STRUCTURED_OUTPUTS,
        ) 

        return instructor_client.chat.completions.create(
            model="gemini-2.5-flash",
            messages=[
                {
                    "role": "system",
                    "content": "You are a highly precise autonomous insurance claims agent. Extract the required fields from the following FNOL document text"
                },
                {"role": "user", "content": raw_text},
            ],
            response_model = ClaimRoutingOutput,
        )
    
    elif engine == "ollama":
        # Secondary Path: Cirect local compute via Ollama API (No OpenAI Dependencies)
        url = "http://localhost:11434/api/generate"

        # 1. Generate the strict JSON schema for Pydantic
        schema_dict = ClaimRoutingOutput.model_json_schema()
        # 2. Convert it to a formatted string so the LLM can easily read it
        schema_instructions = json.dumps(schema_dict, indent=2)
        
        # 3. Aggresive Prompting to prevent Wrapper Hallucinations
        prompt = (
            "You are a precise insurance claims agent. Extract the required fields "
            "from the following FNOL document text into the provided JSON structure.\n\n"
            f"Text:\n{raw_text}"
        )

        payload = {
            "model": local_model,
            "prompt": prompt,
            "format": schema_dict,
            "stream": False
        }

        try:
            response = requests.post(url, json=payload)
            response.raise_for_status()

            # 4. Defensive parsing the raw JSON back into the strict Pydantic Schema
            raw_json = response.json().get("response", "{}")
            raw_dict = json.loads(raw_json)

            # The Quick-fixer script incase Llama wrapped everything in a single hallucinated parent root key
            if len(raw_dict.keys()) == 1:
                first_key = list(raw_dict.keys())[0]
                # Checking if the model ignored the instructions and used a wrapper anyways
                if first_key not in {"extractedFields", "missingFields", "recommendedRoute", "reasoning"}:
                    raw_dict = raw_dict[first_key]

            return ClaimRoutingOutput.model_validate(raw_dict)
        
        except requests.exceptions.RequestException as e:
            raise RuntimeError(f"Ollama connection failed. Ensure the local daemon is running. Error: {e}")
        except Exception as e:
            raise RuntimeError(f"Failed to validate Ollama JSON output against Pydantic Schema: {e}")
    
    else:
        raise ValueError(f"Unknown engine: {engine}, Use 'gemini' or 'ollama'.")