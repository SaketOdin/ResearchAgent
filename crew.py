from crewai import Agent, Task, Crew, Process, LLM
from tools_custom import YouTubeTool, DuckDuckGoSearchTool

# Define tools
# No file access here: web pages and transcripts are untrusted, and a page could tell the agent to
# read local files such as .env and put them in the report.
search_tool = DuckDuckGoSearchTool()
youtube_tool = YouTubeTool()

# Define LLM
# We will define the LLM inside the class now based on user choice

class ResearchCrew:
    def __init__(self, topic, model_provider="openai", api_key=None, allow_human_input=False, team_type="General"):
        self.topic = topic
        self.allow_human_input = allow_human_input
        self.model_provider = model_provider.lower()
        self.api_key = api_key
        self.team_type = team_type

        # Configure LLM based on provider
        if self.model_provider == "google":
            self.llm = LLM(
                model="gemini/gemini-2.5-pro",
                api_key=self.api_key
            )
        else:
            # Default to OpenAI
            self.llm = LLM(
                model="openai/gpt-4o",
                api_key=self.api_key
            )

    def _get_config(self):
        """Returns the configuration for Agents and Tasks based on Team Type."""
        if self.team_type == "Technical Architect":
            return {
                "researcher": {
                    "role": "Principal Solutions Architect",
                    "goal": f"Analyze technical trade-offs, architectural patterns, and implementation details for {self.topic}",
                    "backstory": "You are a distinguished architect who looks for scalability, security, and clean code patterns. You prefer depth over breadth."
                },
                "writer": {
                    "role": "Lead Technical Writer",
                    "goal": "Create a technical specification document with diagrams and code",
                    "backstory": "You convert complex architectural concepts into clear, actionable technical documents."
                },
                "editor": {
                    "role": "CTO",
                    "goal": "Ensure technical accuracy and feasibility",
                    "backstory": "You review all technical proposals for soundness and alignment with best practices."
                },
                "task_research": f"""Deep dive into {self.topic}. Focus on architecture, libraries, and code implementation details. 
                                     Identify pros/cons and design patterns.""",
                "task_write": f"""Write a technical design document on {self.topic}.
                                  CRITICAL REQUIREMENTS:
                                  1. Use **Mermaid.js** diagrams to show process flows (e.g., sequence or flowchart).
                                  2. Provide **Code Snippets** for key implementation parts.
                                  3. Structure it as a formal Architecture Decision Record (ADR) or Technical Guide.""",
                "task_edit": "Verify the code snippets are valid and the Mermaid diagrams make sense. Ensure technical precision."
            }
        
        elif self.team_type == "Finance":
             return {
                "researcher": {
                    "role": "Senior Financial Analyst",
                    "goal": f"Gather financial data, market trends, and risk assessment for {self.topic}",
                    "backstory": "You are a Wall Street veteran who loves data, tables, and forecasting."
                },
                "writer": {
                    "role": "Investment Strategist",
                    "goal": "Write a comprehensive investment memo or market report",
                    "backstory": "You write for high-net-worth individuals, focusing on ROI, risk, and market opportunity."
                },
                "editor": {
                    "role": "Portfolio Manager",
                    "goal": "Ensure financial advice is sound and data is accurate",
                    "backstory": "You double-check every number and ensure the tone is professional and trustworthy."
                },
                "task_research": f"""Collect detailed financial data on {self.topic}. Look for revenue, growth rates, stock performance, and market size.""",
                "task_write": f"""Create a detailed Financial Report on {self.topic}.
                                  CRITICAL REQUIREMENTS:
                                  1. Use **Markdown Tables** to present data.
                                  2. Analyze risks vs rewards deeply.
                                  3. Maintain a professional, objective tone.""",
                "task_edit": "Check all tables for formatting. Ensure no speculative claims are made without evidence."
            }
            
        else: # General
            return {
                "researcher": {
                    "role": "Senior Research Analyst",
                    "goal": f"Uncover cutting-edge developments in {self.topic}",
                    "backstory": "You work at a leading tech think tank. Your expertise lies in identifying emerging trends."
                },
                "writer": {
                    "role": "Tech Content Strategist",
                    "goal": "Craft compelling content on tech advancements",
                    "backstory": "You are a renowned Content Strategist. You transform complex concepts into compelling narratives."
                },
                "editor": {
                    "role": "Chief Editor",
                    "goal": "Ensure content quality and clarity",
                    "backstory": "You check for clarity, tone, and accuracy. You hate jargon."
                },
                "task_research": f"""Conduct a comprehensive analysis of {self.topic}. Identify key trends and impacts.""",
                "task_write": f"""Develop an engaging, detailed summary about {self.topic}. 
                                  Make it informative yet accessible. Use clear headings and bullet points.""",
                "task_edit": "Ensure the writing plays well with a general audience. Fix flow and grammar."
            }

    def run(self):
        config = self._get_config()
        
        # 1. Define Agents
        researcher = Agent(
            role=config["researcher"]["role"],
            goal=config["researcher"]["goal"],
            backstory=config["researcher"]["backstory"],
            verbose=True,
            allow_delegation=False,
            tools=[search_tool, youtube_tool],
            llm=self.llm
        )

        writer = Agent(
            role=config["writer"]["role"],
            goal=config["writer"]["goal"],
            backstory=config["writer"]["backstory"],
            verbose=True,
            allow_delegation=False,
            llm=self.llm
        )

        editor = Agent(
            role=config["editor"]["role"],
            goal=config["editor"]["goal"],
            backstory=config["editor"]["backstory"],
            verbose=True,
            allow_delegation=True,
            llm=self.llm
        )

        # 2. Define Tasks
        task1 = Task(
            description=config["task_research"],
            agent=researcher,
            expected_output=f"A raw research document aimed at answering: {self.topic}"
        )

        task2 = Task(
            description=config["task_write"],
            agent=writer,
            expected_output="A final detailed document in Markdown format."
        )

        task3 = Task(
            description=config["task_edit"],
            agent=editor,
            expected_output="A polished, final version of the document.",
            human_input=self.allow_human_input # <--- Configurable now
        )

        # 3. Instantiate Crew
        crew = Crew(
            agents=[researcher, writer, editor],
            tasks=[task1, task2, task3],
            verbose=True,
            process=Process.sequential 
        )

        # 4. Kickoff
        result = crew.kickoff()
        return result
