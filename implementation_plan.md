# Research Agent 2.0 - Implementation Plan

We are upgrading the agent to be a full-fledged Research Suite.

## Proposed Changes

### 1. New Tools (Capability Upgrade)
*   **File Reading**: Use `FileReadTool` (from crewai_tools) to let agents read local `.md`, `.txt`, `.pdf` files.
*   **YouTube**: Create a custom `YouTubeTool` using `youtube-transcript-api` to get video context.

### 2. Human-in-the-Loop
*   **Mechanism**: Set `human_input=True` on the **Chef Editor's** task.
*   **Flow**: After the Writer finishes, the generic script pauses. The user is prompted to provide feedback. The Editor then incorporates it.

### 3. Multi-Format Output
*   **PDF**: Use `markdown-pdf` to convert the final report.
*   **PPT**: Use `python-pptx` to generate a slide deck from the report content.

## Dependency Updates
*   `crewai[tools]` (includes standard tools)
*   `weasyprint` or `markdown2` + `pdfkit` (for PDF)
*   `python-pptx`
*   `youtube-transcript-api`
*   `chromadb`

## Structure Changes

### [MODIFY] `crew.py`
*   Import new tools.
*   Set `human_input=True` in Task 3 (Editor).

### [MODIFY] `main.py`
*   Post-processing: Take the result string and pass it to a new `export.py` module.

### [NEW] `tools_custom.py`
*   Custom YouTube tool definition.

### [NEW] `export.py`
*   Functions to turn Markdown -> PDF and Markdown -> PPTX.

## Logic Flow
1.  **User** starts `main.py`.
2.  **Researcher** uses Google + YouTube + Local Files.
4.  **Writer** drafts report.
5.  **Editor** asks User: "How is this?" (CLI input).
6.  **User** gives feedback.
7.  **Editor** finalizes.
8.  **Main** script generates `report.pdf` and `presentation.pptx`.
