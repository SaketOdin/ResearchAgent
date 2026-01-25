# 🕵️ Agentic Research Crew

A powerful, autonomous AI Research Team built with **CrewAI** and **Streamlit**.
This agent uses a team of AI experts (Researcher, Writer, Editor) to conduct deep web research, analyze YouTube videos, and produce professional reports in PDF and PowerPoint formats.

## 🌟 Features

*   **Multi-Model Support**: Switch between **OpenAI GPT-4o** and **Google Gemini 1.5 Pro**.
*   **Dynamic Team Personas**:
    *   🏗️ **Technical Architect**: Produces technical specs with **Mermaid diagrams** and code snippets.
    *   📈 **Finance Team**: Generates investment memos with data tables and risk analysis.
    *   🌐 **General Research**: Writes engaging, accessible summaries.
*   **Advanced Tools**:
    *   🔍 **DuckDuckGo Search**: Privacy-focused web searching.
    *   📺 **YouTube Analysis**: Reads video transcripts to include insights from video content.
    *   📂 **Local File Reading**: Can read PDFs/Docs from the local directory.
*   **Human-in-the-Loop**:
    *   (Console Mode) The "Chief Editor" agent pauses to ask for your feedback before finalizing the report.
*   **Export**: Automatically generates `final_report.pdf` and `final_presentation.pptx`.

## 🚀 Installation

1.  **Clone the repository** (or navigate to the folder).
2.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

## ⚙️ Configuration

You can provide API keys via the Web UI, or set them in a `.env` file for convenience:

```env
# .env file
OPENAI_API_KEY=sk-proj-...
GEMINI_API_KEY=AIzaSy...
```

## 🖥️ Usage

### 1. Web Interface (Recommended)
The easiest way to use the agent.

```bash
streamlit run app.py
```
*   Select your **LLM Provider** (OpenAI/Google).
*   Select your **Team Persona**.
*   Enter a topic and click **Start Research**.
*   View the real-time "Thought Process" logs.
*   Download the final PDF & PowerPoint.

### 2. Console / CLI
Best for debugging or if you want strict **Human Feedback** (the agent will pause and ask you for critique).

```bash
python main.py "The Future of Quantum Computing"
```

## 🧠 Architecture

The system uses **CrewAI** to orchestrate three autonomous agents:

1.  **Senior Research Analyst**: Scours the web and YouTube for data.
2.  **Content Strategist**: Synthesizes the data into a structured draft.
3.  **Chief Editor**: Reviews the draft against the "Team Persona" guidelines and polishes it.

### File Structure
*   `app.py`: Streamlit Web Application.
*   `main.py`: CLI Entry point.
*   `crew.py`: Core logic defining Agents, Tasks, and Tools.
*   `tools_custom.py`: Custom wrappers for DuckDuckGo and YouTube.
*   `export.py`: PDF and PPTX generation logic.
