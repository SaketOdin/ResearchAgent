import streamlit as st
import os

# Disable CrewAI Telemetry to avoid signal handler errors in Streamlit
os.environ["CREWAI_TELEMETRY_OPT_OUT"] = "true"

import sys
import tempfile
import threading
from io import StringIO
from dotenv import load_dotenv
from crew import ResearchCrew
from export import save_to_pdf, save_to_pptx

# Page Config
st.set_page_config(page_title="Agentic Research Crew", page_icon="🕵️", layout="wide")

# Load Env
load_dotenv()

# Title
st.title("🕵️ Automatic Research Agent Team")
st.markdown("Your personal army of AI researchers, writers, and editors.")

# Sidebar - Config
with st.sidebar:
    st.header("Configuration")
    
    # Model Selection
    model_choice = st.selectbox("Select AI Model", ["OpenAI GPT-4o", "Google Gemini 1.5 Pro"])
    
    api_key = None
    
    if model_choice == "OpenAI GPT-4o":
        provider_name = "openai"
        api_key = st.text_input("Enter OpenAI API Key", type="password")
                
    elif model_choice == "Google Gemini 1.5 Pro":
        provider_name = "google"
        api_key = st.text_input("Enter Gemini API Key", type="password")
    
    st.info("This agent uses DuckDuckGo for search and YouTube transcripts.")
    
    st.markdown("---")
    st.subheader("Team Persona")
    team_type = st.selectbox("Select Research Team", ["General", "Technical Architect", "Finance"])

# Main Input
topic = st.text_input("What would you like to research today?", placeholder="e.g. The Future of Quantum Computing in 2025")

@st.cache_resource
def run_lock():
    """Shared by all visitors. sys.stdout is process-wide, so two runs at once would show one
    visitor's agent log to another."""
    return threading.Lock()

# Capture Stdout class
class StreamlitCapturer(StringIO):
    def __init__(self, container):
        super().__init__()
        self.container = container
        self.buffer = ""

    def write(self, s):
        self.buffer += s
        # In a real app we might want to clean up ANSI codes
        self.container.code(self.buffer[-2000:], language="text") # Show last 2000 chars

# Run Logic
if st.button("Start Research") and topic:
    
    if not api_key:
        st.error(f"Please provide an API Key for {model_choice}.")
        st.stop()

    result_container = st.empty()
    logs_expander = st.expander("Show Agent Thoughts (Logs)", expanded=True)
    
    # We will capture the terminal output to show it in the UI
    log_placeholder = logs_expander.empty()
    
    # Run the Crew
    try:
        with st.spinner(f"The {team_type} team is working... (This may take 1-2 minutes)"), run_lock():
            # Capture stdout
            capture = StreamlitCapturer(log_placeholder)
            
            # Use 'tee' behavior if possible, but for simplicity just redirect
            # Note: CrewAI prints to stdout directly.
            # We are modifying stdout to write to our Streamlit container
            original_stdout = sys.stdout
            sys.stdout = capture
            try:
                # Initialize Crew with dynamic model and key
                crew = ResearchCrew(
                    topic, 
                    model_provider=provider_name, 
                    api_key=api_key, 
                    allow_human_input=False,
                    team_type=team_type
                )
                result = crew.run()
            finally:
                sys.stdout = original_stdout
            
            st.success("Research Complete!")
            
            # Display Result
            st.subheader("Final Report")
            st.markdown(str(result))
            
            # Export Functionality
            # Generate files in a private folder, so visitors never get each other's report
            with tempfile.TemporaryDirectory() as folder:
                pdf_path = os.path.join(folder, "report.pdf")
                pptx_path = os.path.join(folder, "presentation.pptx")
                save_to_pdf(str(result), pdf_path)
                save_to_pptx(str(result), pptx_path)
                with open(pdf_path, "rb") as f:
                    pdf_bytes = f.read()
                with open(pptx_path, "rb") as f:
                    pptx_bytes = f.read()
            
            # Download Buttons
            col1, col2 = st.columns(2)
            with col1:
                st.download_button(
                    label="📄 Download PDF Report",
                    data=pdf_bytes,
                    file_name="research_report.pdf",
                    mime="application/pdf"
                )
            with col2:
                st.download_button(
                    label="📊 Download PowerPoint",
                    data=pptx_bytes,
                    file_name="research_presentation.pptx",
                    mime="application/vnd.openxmlformats-officedocument.presentationml.presentation"
                )

    except Exception as e:
        st.error(f"An error occurred: {str(e)}")
