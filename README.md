# Research Agent

**A researcher, a writer and an editor, all AI**

You type a topic. Three AI agents then work one after another: the first searches the web, the second writes a report, and the third improves it.

## Contents

- [The problem](#the-problem)
- [The solution](#the-solution)
- [Architecture](#architecture)
- [High-level design](#high-level-design)
- [Low-level design](#low-level-design)
- [Design decisions](#design-decisions)
- [How to run](#how-to-run)
- [Configuration](#configuration)
- [Where to start reading](#where-to-start-reading)
- [Known limits](#known-limits)
- [Glossary](#glossary)

## The problem

A good research report means searching, reading, writing and checking. Asking one AI question gives a quick answer with no current sources, one style for every reader, and nothing you can hand to a colleague as a document.

## The solution

Three AI agents work like a small editorial team:

1. The **researcher** searches the web and reads video transcripts.
2. The **writer** turns the notes into a report.
3. The **editor** improves it.

You choose the team (general, technical or finance) and the model (OpenAI or Google), watch the work live, and download the report as PDF or PowerPoint.

## Architecture

```mermaid
flowchart LR
    n_user["You<br/>topic and key"]
    n_app["Web page<br/>Streamlit"]
    n_cli["Command line<br/>same team"]
    n_flow["Azure flow<br/>same team"]
    n_crew["Research crew<br/>three agents"]
    n_cfg["Team type<br/>roles and tasks"]
    n_web["Web search<br/>DuckDuckGo"]
    n_yt["YouTube<br/>transcripts"]
    n_exp["Export<br/>PDF and slides"]
    n_user --> n_app
    n_user --> n_cli
    n_user --> n_flow
    n_cli --> n_crew
    n_app --> n_crew
    n_flow --> n_crew
    n_crew --> n_cfg
    n_crew --> n_web
    n_crew --> n_yt
    n_crew --> n_exp
```

## High-level design

### Main parts

| Part | What it is responsible for | Code |
|---|---|---|
| **You** | Choose a model and a team. |  |
| **Web page** | Starts the team and shows its log. | [`app.py`](app.py) |
| **Command line** | You can also give feedback at the end. | [`main`](main.py) |
| **Azure flow** | Lets Azure Prompt Flow start it. | [`run_research_crew`](wrapper.py) |
| **Research crew** | Researcher, writer and editor in order. | [`ResearchCrew`](crew.py) |
| **Team type** | Words that turn the team into experts. | [`ResearchCrew._get_config`](crew.py) |
| **Web search** | Finds pages. | [`DuckDuckGoSearchTool`](tools_custom.py) |
| **YouTube** | Reads what was said in a video. | [`YouTubeTool`](tools_custom.py) |
| **Export** | Turns the report into files. | [`save_to_pptx`](export.py) |

### Layers

| Layer | Purpose | Where |
|---|---|---|
| Ways to start | Web page, command line and Azure | [`app.py`](app.py), [`main.py`](main.py), [`wrapper.py`](wrapper.py) |
| The team | Agents and their tools | [`crew.py`](crew.py), [`tools_custom.py`](tools_custom.py) |
| Output | PDF and PowerPoint | [`export.py`](export.py) |

### Tech stack

| Technology | Used for |
|---|---|
| CrewAI | Runs the team of agents |
| OpenAI or Google Gemini | The AI model; you choose |
| Streamlit | The web page |
| DuckDuckGo and YouTube | Where facts come from |
| markdown-pdf, python-pptx | Make the files |

## Low-level design

### Step by step: one report from the web page

1. You enter a topic and a key and press "Start Research". [`app.py`](app.py)
2. Only one run at a time is allowed, so logs do not mix. [`run_lock`](app.py)
3. The team is built for the chosen type. [`ResearchCrew._get_config`](crew.py)
4. Researcher, writer and editor work one after another. [`ResearchCrew.run`](crew.py)
5. The log is shown while they work. [`StreamlitCapturer.write`](app.py)
6. The report becomes a PDF and a slide file. [`save_to_pdf`](export.py)
7. You download them; the server's copies are deleted. [`app.py`](app.py)

### Step by step: the research step

1. The researcher decides to search the web. [`DuckDuckGoSearchTool._run`](tools_custom.py)
2. It may read a video's text, up to 4,000 characters. [`YouTubeTool._run`](tools_custom.py)
3. Its notes are handed to the writer. [`ResearchCrew.run`](crew.py)

### The three tasks

| Agent | Tools | Hands over |
|---|---|---|
| Senior Research Analyst | DuckDuckGo search, YouTube transcript | Notes with sources |
| Content Strategist | none | Draft report |
| Chief Editor | none; may ask the others for more | Final report |

They run one after another (`Process.sequential`). On the command line, the editor stops and asks for your feedback before finishing.

### Teams

| Team | Report style |
|---|---|
| General | An easy-to-read summary |
| Technical Architect | Technical detail with diagrams and code |
| Finance | Investment memo with tables and risks |

### Models

`openai/gpt-4o` or `gemini/gemini-2.5-pro`.

### Safety and limits in the code

- The agents have **no tool for local files**. A web page with hidden instructions could otherwise make them read your secrets.
- One run at a time in the web page, because the live log is shared by the whole program.
- A transcript is cut at 4,000 characters, and slide text at 1,000 per slide.
- Finished files are sent to you and deleted from the server.

## Design decisions

| Decision | Why |
|---|---|
| Three roles instead of one | Each agent has one clear job |
| Only the researcher has tools | The others work with what was found |
| No access to local files | A web page could trick an agent into reading your secrets |
| One run at a time | The log is shared by the whole program and would mix visitors |

## How to run

```bash
pip install -r requirements.txt
streamlit run app.py                                   # web page
python main.py "The Future of Quantum Computing"      # terminal, asks for feedback
```

With Docker (terminal version):

```bash
docker build -t research-agent .
docker run -it --env-file .env research-agent "The Future of Quantum Computing"
```

[`flow.dag.yaml`](flow.dag.yaml) and [`wrapper.py`](wrapper.py) let Azure Prompt Flow start the same team.

## Configuration

Enter the key in the web page, or put it in a `.env` file:

```env
OPENAI_API_KEY=your-openai-key
GEMINI_API_KEY=your-gemini-key
```

## Where to start reading

| File | What you will find |
|---|---|
| [`crew.py`](crew.py) | The team and the order of work |
| [`tools_custom.py`](tools_custom.py) | How a tool is made |
| [`app.py`](app.py) | How the page starts it all |
| [`export.py`](export.py) | How files are made |

## Known limits

- The report can contain mistakes; check facts before you use it.
- Slides are cut at 1,000 characters each, so long parts are shortened.
- The menu says "Gemini 1.5 Pro", but the code uses Gemini 2.5 Pro.
- There are no automated tests.

## Glossary

| Word | Meaning |
|---|---|
| **Crew** | CrewAI's word for a team of agents |
| **Task** | One piece of work with an expected result |
| **Backstory** | Text that gives an agent its character |
| **Prompt injection** | Hidden instructions in a web page that try to trick an AI |
| **Transcript** | The spoken words of a video as text |
