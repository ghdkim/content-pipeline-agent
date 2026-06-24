import json
from typing import Any, List, Type, TypeVar

from crewai import LLM
from crewai.agent import Agent
from crewai.flow.flow import Flow, listen, or_, router, start
from dotenv import load_dotenv
from pydantic import BaseModel

from seo_crew import SeoCrew
from tools import web_search_tool
from virality_crew import ViralityCrew

load_dotenv()


class BlogPost(BaseModel):
    title: str
    subtitle: str
    sections: List[str]


class Tweet(BaseModel):
    content: str
    hashtags: str


class LinkedInPost(BaseModel):
    hook: str
    content: str
    call_to_action: str


class Score(BaseModel):
    score: int = 0
    reason: str = ""


class ContentPipelineState(BaseModel):
    # Inputs
    content_type: str = ""
    topic: str = ""

    # Internal
    max_length: int = 0
    research: str = ""
    score: Score | None = None
    revision_count: int = 0
    max_revisions: int = 2

    # Content
    blog_post: BlogPost | None = None
    tweet: Tweet | None = None
    linkedin_post: LinkedInPost | None = None


T = TypeVar("T", bound=BaseModel)


def output_to_text(output: Any) -> str:
    """Convert CrewAI/LiteAgent output into a clean string for state storage."""
    if output is None:
        return ""

    if isinstance(output, str):
        return output

    # CrewOutput usually exposes .raw and/or .pydantic
    raw = getattr(output, "raw", None)
    if isinstance(raw, str) and raw.strip():
        return raw

    pydantic_output = getattr(output, "pydantic", None)
    if isinstance(pydantic_output, BaseModel):
        return pydantic_output.model_dump_json(indent=2)

    if isinstance(output, BaseModel):
        return output.model_dump_json(indent=2)

    return str(output)


def parse_llm_output(result: Any, model: Type[T]) -> T:
    """Parse LLM output whether CrewAI returns a Pydantic object, JSON string, or CrewOutput."""
    if isinstance(result, model):
        return result

    pydantic_output = getattr(result, "pydantic", None)
    if isinstance(pydantic_output, model):
        return pydantic_output

    raw = getattr(result, "raw", None)
    if raw is not None:
        result = raw

    if isinstance(result, bytes | bytearray):
        result = result.decode("utf-8")

    if isinstance(result, str):
        text = result.strip()
        try:
            return model.model_validate_json(text)
        except Exception:
            # Fallback for responses that contain JSON inside surrounding text.
            start_idx = text.find("{")
            end_idx = text.rfind("}")
            if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
                return model.model_validate_json(text[start_idx : end_idx + 1])
            raise

    if isinstance(result, dict):
        return model.model_validate(result)

    return model.model_validate(result)


class ContentPipelineFlow(Flow[ContentPipelineState]):
    @start()
    def init_content_pipeline(self):
        self.state.content_type = self.state.content_type.lower().strip()
        self.state.topic = self.state.topic.strip()

        if self.state.content_type not in ["tweet", "blog", "linkedin"]:
            raise ValueError("content_type must be one of: tweet, blog, linkedin.")

        if not self.state.topic:
            raise ValueError("topic cannot be blank.")

        if self.state.content_type == "tweet":
            self.state.max_length = 150
        elif self.state.content_type == "blog":
            self.state.max_length = 800
        elif self.state.content_type == "linkedin":
            self.state.max_length = 500

    @listen(init_content_pipeline)
    def conduct_research(self):
        researcher = Agent(
            role="Head Researcher",
            backstory=(
                "You're like a digital detective who loves digging up fascinating facts "
                "and insights. You have a knack for finding the good stuff that others miss."
            ),
            goal=f"Find the most interesting and useful info about {self.state.topic}",
            tools=[web_search_tool],
            verbose=False,
        )

        result = researcher.kickoff(
            f"Find the most interesting and useful info about {self.state.topic}. "
            "Return concise research notes with useful facts, trends, and source URLs."
        )
        self.state.research = output_to_text(result)

    @router(conduct_research)
    def conduct_research_router(self):
        if self.state.content_type == "blog":
            return "make_blog"
        if self.state.content_type == "tweet":
            return "make_tweet"
        return "make_linkedin_post"

    @listen(or_("make_blog", "remake_blog"))
    def handle_make_blog(self):
        llm = LLM(model="openai/gpt-5.4-nano", response_format=BlogPost)

        if self.state.blog_post is None:
            prompt = f"""
Create an SEO-friendly blog post about: {self.state.topic}

Requirements:
- Return only a valid BlogPost object.
- title: strong SEO title
- subtitle: short supporting subtitle
- sections: 4-6 useful sections, each written as a complete paragraph or short section
- Keep the total content under about {self.state.max_length} words.

Research:
{self.state.research}
"""
        else:
            print("Remaking blog.")
            self.state.revision_count += 1
            prompt = f"""
Improve this blog post about {self.state.topic}.

It received a weak SEO score because: {self.state.score.reason if self.state.score else 'No reason provided.'}

Current blog post:
{self.state.blog_post.model_dump_json(indent=2)}

Research:
{self.state.research}

Return only a valid BlogPost object.
"""

        result = llm.call(prompt)
        self.state.blog_post = parse_llm_output(result, BlogPost)

    @listen(or_("make_tweet", "remake_tweet"))
    def handle_make_tweet(self):
        llm = LLM(model="openai/gpt-5.4-nano", response_format=Tweet)

        if self.state.tweet is None:
            prompt = f"""
Create a viral tweet about: {self.state.topic}

Requirements:
- Return only a valid Tweet object.
- content: one punchy tweet under {self.state.max_length} characters if possible
- hashtags: 2-4 relevant hashtags as one string

Research:
{self.state.research}
"""
        else:
            self.state.revision_count += 1
            prompt = f"""
Improve this tweet about {self.state.topic}.

It received a weak virality score because: {self.state.score.reason if self.state.score else 'No reason provided.'}

Current tweet:
{self.state.tweet.model_dump_json(indent=2)}

Research:
{self.state.research}

Return only a valid Tweet object.
"""

        result = llm.call(prompt)
        self.state.tweet = parse_llm_output(result, Tweet)

    @listen(or_("make_linkedin_post", "remake_linkedin_post"))
    def handle_make_linkedin_post(self):
        llm = LLM(model="openai/gpt-5.4-nano", response_format=LinkedInPost)

        if self.state.linkedin_post is None:
            prompt = f"""
Create a LinkedIn post about: {self.state.topic}

Requirements:
- Return only a valid LinkedInPost object.
- hook: strong first line
- content: useful, professional, human-sounding post under about {self.state.max_length} words
- call_to_action: simple closing question or CTA

Research:
{self.state.research}
"""
        else:
            self.state.revision_count += 1
            prompt = f"""
Improve this LinkedIn post about {self.state.topic}.

It received a weak virality score because: {self.state.score.reason if self.state.score else 'No reason provided.'}

Current LinkedIn post:
{self.state.linkedin_post.model_dump_json(indent=2)}

Research:
{self.state.research}

Return only a valid LinkedInPost object.
"""

        result = llm.call(prompt)
        self.state.linkedin_post = parse_llm_output(result, LinkedInPost)

    @listen(handle_make_blog)
    def check_seo(self):
        result = (
            SeoCrew()
            .crew()
            .kickoff(
                inputs={
                    "topic": self.state.topic,
                    "blog_post": self.state.blog_post.model_dump_json(indent=2),
                }
            )
        )
        self.state.score = parse_llm_output(result, Score)

    @listen(or_(handle_make_tweet, handle_make_linkedin_post))
    def check_virality(self):
        content = (
            self.state.tweet.model_dump_json(indent=2)
            if self.state.content_type == "tweet"
            else self.state.linkedin_post.model_dump_json(indent=2)
        )

        result = (
            ViralityCrew()
            .crew()
            .kickoff(
                inputs={
                    "topic": self.state.topic,
                    "content_type": self.state.content_type,
                    "content": content,
                }
            )
        )
        self.state.score = parse_llm_output(result, Score)

    @router(or_(check_seo, check_virality))
    def score_router(self):
        score = self.state.score or Score()

        # Score crews use 0-10. Accept content at 7+ or stop after max revisions.
        if score.score >= 7 or self.state.revision_count >= self.state.max_revisions:
            return "check_passed"

        if self.state.content_type == "blog":
            return "remake_blog"
        if self.state.content_type == "linkedin":
            return "remake_linkedin_post"
        return "remake_tweet"

    @listen("check_passed")
    def finalize_content(self):
        print("🎉 Finalizing content...")

        if self.state.content_type == "blog":
            print(f"📝 Blog Post: {self.state.blog_post.title}")
            print(f"🔍 SEO Score: {self.state.score.score}/10")
        elif self.state.content_type == "tweet":
            print(f"🐦 Tweet: {self.state.tweet.content}")
            print(f"🚀 Virality Score: {self.state.score.score}/10")
        elif self.state.content_type == "linkedin":
            print(f"💼 LinkedIn Hook: {self.state.linkedin_post.hook}")
            print(f"🚀 Virality Score: {self.state.score.score}/10")

        print("✅ Content ready for publication!")

        final_content = (
            self.state.linkedin_post
            if self.state.content_type == "linkedin"
            else self.state.tweet
            if self.state.content_type == "tweet"
            else self.state.blog_post
        )

        print(json.dumps(final_content.model_dump(), indent=2, ensure_ascii=False))
        return final_content


if __name__ == "__main__":
    flow = ContentPipelineFlow()

    flow.kickoff(
        inputs={
            "content_type": "blog",
            "topic": "Future of AI in Healthcare",
        },
    )

    # To generate a flow diagram, uncomment this:
    # flow.plot()
