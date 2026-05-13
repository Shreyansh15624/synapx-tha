# Synapx Autonomous Insurance Claims Processing Agent

**Author:** Shreyansh Vajroju  
**Built for:** Synapx Technical Assessment

A lightweight, highly resilient Command Line Interface (CLI) agent designed to autonomously ingest First Notice of Loss (FNOL) documents, extract structured data, and route claims based on deterministic business rules. 

## 🏗️ Core Architecture & Engineering Design Choices

This pipeline was engineered with a strict focus on data privacy, system stability, and dependency minimization—crucial factors in fintech and insurance engineering environments.

### 1. Dual-Engine Extraction (Privacy-First)
Handling Personally Identifiable Information (PII) requires architectural flexibility. This agent implements a Factory Pattern to support two distinct extraction engines:
* **Primary Engine (Google Gemini 2.5 Flash):** Utilized via the official `google-genai` SDK and `instructor` for lightning-fast, zero-shot structured data extraction.
* **Fallback Engine (Local Ollama):** For air-gapped, high-privacy environments, the agent can bypass external APIs entirely and run local compute (e.g., Llama 3) via direct `requests` to the local daemon.

### 2. Zero-OpenAI Dependency Diet
To prevent ecosystem bloat, this project deliberately avoids wrapping the architecture in the heavy OpenAI SDK. The local Ollama integration uses a raw HTTP POST request with **Grammar Constraints** (passing the Pydantic JSON schema directly into the `format` parameter) to physically prevent the LLM from hallucinating wrapper keys, ensuring 100% adherence to the data contract.

### 3. Deterministic Routing (LLMs Parse, Python Decides)
Large Language Models are excellent at unstructured data ingestion but unreliable for final business decisions. The extraction engine's sole job is to populate strict `Pydantic` models. The actual routing (Fast-track, Specialist Queue, Investigation Flag) is handled by a pure, deterministic Python module (`core/router.py`) that strictly enforces Synapx's hierarchical business rules and actively overrides missing data.

## 🛠️ Technology Stack

* **Environment / Packaging:** `uv` (Fast, deterministic dependency resolution)
* **Language:** Python 3.12+
* **Document Ingestion:** `PyMuPDF` (`fitz`) - Lightning-fast, C-bound PDF text scraping.
* **Data Validation:** `Pydantic` (v2)
* **LLM Orchestration:** `instructor` (Strict structured outputs)
* **CLI Interface:** `Typer` & `Rich` (For robust, color-coded terminal execution)

## 📂 Project Structure

```text
synapx-tha/
├── core/
│   ├── schemas.py      # Strict Pydantic models defining the data contract
│   ├── parser.py       # PyMuPDF ingestion and token-optimization logic
│   ├── extractor.py    # Dual-engine LLM factory (Gemini / Ollama)
│   └── router.py       # Deterministic Python business logic rules
├── data/               # Target directory for raw FNOL PDFs
├── output/             # Auto-generated JSON payload results
├── main.py             # CLI Entry point
├── pyproject.toml      # Dependency declarations
└── uv.lock             # Deterministic environment lockfile

```

## 🚀 Installation & Setup

This project uses `uv` for lightning-fast, reproducible environments.

1. **Clone the repository:**
    ```bash
    git clone https://github.com/Shreyansh15624/synapx-tha.git
    cd synapx-tha
    ```


2. **Sync the environment:**
    ```bash
    uv sync
    ```


3. **Configure Environment Variables:** Create a `.env` file in the root directory and add your Google Gemini API key.
    ```env
    GEMINI_API_KEY="your_api_key_here"
    ```



## 💻 Execution & Usage

The CLI is built with `Typer` and provides rich terminal feedback. Place your target PDFs inside the `data/` folder before running.

**Standard Execution (Gemini API - Default)**
Processes all PDFs in the target directory using the primary extraction engine.

```bash
uv run main.py data/

```

**Air-Gapped Execution (Local Ollama Compute)**
Bypasses the cloud entirely and extracts data using local hardware. *(Requires the Ollama daemon to be active on port 11434).*

```bash
uv run main.py data/ --engine ollama --model llama3

```

**Process a Specific File with Custom Output**

```bash
uv run main.py data/ACORD-Automobile-Loss-Notice-12.05.16.pdf --output ./custom_results

```

**View CLI Documentation**

```bash
uv run main.py --help

```