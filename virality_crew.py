from crewai import Agent, Crew, Task
from crewai.project import CrewBase, agent, crew, task
from pydantic import BaseModel, Field


class Score(BaseModel):
    score: int = Field(..., ge=0, le=10)
    reason: str


@CrewBase
class ViralityCrew:
    @agent
    def virality_expert(self):
        return Agent(
            role="Social Media Virality Expert",
            goal=(
                "Analyze social media content for viral potential and provide "
                "a strict score with actionable feedback."
            ),
            backstory="""
You are a social media strategist with deep expertise in viral content creation.
You understand Twitter/X and LinkedIn mechanics, including hooks, emotional triggers,
shareability, clarity, timing, and platform-specific formatting.
""",
            verbose=True,
        )

    @task
    def virality_audit(self):
        return Task(
            description="""
Analyze the social media content for viral potential.

Return:
1. A virality score from 0-10 based on:
   - Hook strength
   - Emotional resonance
   - Shareability
   - Call-to-action effectiveness
   - Platform-specific best practices
   - Trending topic alignment
   - Content format optimization

2. A clear reason explaining:
   - What makes this likely to spread, if score is high
   - Critical missing elements, if score is low
   - The single most important improvement needed

Content to analyze:
{content}

Content type:
{content_type}

Target topic:
{topic}
""",
            expected_output="""
Return only a valid Score object:
- score: integer from 0-10
- reason: string explaining the score
""",
            agent=self.virality_expert(),
            output_pydantic=Score,
        )

    @crew
    def crew(self):
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            verbose=True,
        )
