from promptflow.core import tool
from crew import ResearchCrew
import os
from dotenv import load_dotenv

# Load env vars for local testing
load_dotenv()

@tool
def run_research_crew(topic: str) -> str:
    """
    Wrapper function to run the Research Crew within an Azure Prompt Flow.
    """
    print(f"Starting Research Crew for topic: {topic}")
    
    # Ensure API key is present
    if not os.getenv("OPENAI_API_KEY"):
        return "Error: OPENAI_API_KEY not found in environment."

    # Initialize and run the crew
    crew = ResearchCrew(topic)
    result = crew.run()
    
    return str(result)
