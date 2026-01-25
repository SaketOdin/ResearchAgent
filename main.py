import os
import sys
from dotenv import load_dotenv
from crew import ResearchCrew

# Load environment variables
load_dotenv()

def main():
    print("## Welcome to the Agentic Research Crew")
    print("---------------------------------------")

    # Check for API Key
    if not os.getenv("OPENAI_API_KEY") or os.getenv("OPENAI_API_KEY") == "sk-proj-your-key-here":
        print("ERROR: OPENAI_API_KEY is missing in .env file.")
        print("Please add your key to the .env file and try again.")
        return

    # Get Topic
    if len(sys.argv) > 1:
        topic = sys.argv[1]
    else:
        topic = input("What is the topic you want to research? ")

    # Run Crew
    print(f"\nConfiguration: Researching '{topic}'...")
    crew = ResearchCrew(topic, allow_human_input=True)
    result = crew.run()

    print("\n\n########################")
    print("## HERE IS THE REPORT ##")
    print("########################\n")
    print(result)
    
    # Export files
    from export import save_to_pdf, save_to_pptx
    save_to_pdf(str(result), "final_report.pdf")
    save_to_pptx(str(result), "final_presentation.pptx")

if __name__ == "__main__":
    main()
