from crewai.tools import BaseTool
from youtube_transcript_api import YouTubeTranscriptApi
from langchain_community.tools import DuckDuckGoSearchRun

class DuckDuckGoSearchTool(BaseTool):
    name: str = "DuckDuckGo Search"
    description: str = "Search the web for information using DuckDuckGo."

    def _run(self, query: str) -> str:
        search = DuckDuckGoSearchRun()
        return search.run(query)

class YouTubeTool(BaseTool):
    name: str = "YouTube Video Search"
    description: str = (
        "Useful for getting the content of a YouTube video. "
        "Input should be the 11-character video ID (e.g. from the URL ?v=dQw4w9WgXcQ)."
    )

    def _run(self, video_id: str) -> str:
        try:
            transcript_list = YouTubeTranscriptApi.get_transcript(video_id)
            transcript_text = " ".join([item['text'] for item in transcript_list])
            return transcript_text[:4000] # Limit to 4000 chars to avoid token limits
        except Exception as e:
            return f"Error fetching transcript: {str(e)}"
