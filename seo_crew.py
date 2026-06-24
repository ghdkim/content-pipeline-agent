from crewai import Agent, Crew, Task
from crewai.project import CrewBase, agent, crew, task
from pydantic import BaseModel, Field


class Score(BaseModel):
    score: int = Field(..., ge=0, le=10)
    reason: str


@CrewBase
class SeoCrew:
    @agent
    def seo_expert(self):
        return Agent(
            role="SEO Specialist",
            goal=(
                "Analyze blog posts for SEO optimization and provide a strict score "
                "with clear, actionable reasoning."
            ),
            backstory="""
You are an experienced SEO specialist with expertise in content optimization.
You analyze blog posts for keyword usage, title quality, content structure,
readability, search intent alignment, and usefulness.
You are demanding and do not give undeserved high scores.
""",
            verbose=True,
        )

    @task
    def seo_audit(self):
        return Task(
            description="""
Analyze the blog post for SEO effectiveness.

Return:
1. An SEO score from 0-10 based on:
   - Keyword optimization
   - Title effectiveness
   - Content structure
   - Content length and quality
   - Readability
   - Search intent alignment

2. A clear reason explaining:
   - Main strengths, if score is high
   - Critical weaknesses, if score is low
   - The most important improvement needed

Blog post to analyze:
{blog_post}

Target topic:
{topic}
""",
            expected_output="""
Return only a valid Score object:
- score: integer from 0-10
- reason: string explaining the score
""",
            agent=self.seo_expert(),
            output_pydantic=Score,
        )

    @crew
    def crew(self):
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            verbose=True,
        )
