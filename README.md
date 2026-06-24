# 🚀 Content Pipeline Agent (CrewAI)

> An autonomous multi-agent content generation system that researches a topic, writes long-form content, evaluates SEO quality, analyzes virality potential, and continuously improves content before publication.

---

# 📖 Project Overview

Content creation traditionally requires multiple specialists:

- Researchers
- Writers
- SEO Experts
- Content Strategists
- Social Media Specialists

This project automates that workflow using CrewAI Agents and Flows.

Given a topic, the system:

1. Conducts live web research
2. Extracts valuable insights
3. Generates a long-form blog article
4. Evaluates SEO quality
5. Evaluates virality potential
6. Decides whether revisions are needed
7. Refines content automatically
8. Produces publication-ready content

This project demonstrates how autonomous AI agents can collaborate in a structured workflow to create high-quality content with minimal human intervention.

---

# 🎯 Business Problem

Creating quality content is expensive and time-consuming.

A typical content workflow involves:

- Researching a topic
- Writing the article
- Optimizing for SEO
- Reviewing for engagement
- Revising multiple times

This process can take hours or days.

The Content Pipeline Agent reduces that effort by creating an automated content production pipeline powered by AI agents.

---

# 🏗 System Architecture

```text
User Topic
     │
     ▼
Research Agent
     │
     ▼
Blog Writer Agent
     │
     ▼
─────────────────────────
Content Evaluation Layer
─────────────────────────
     │
 ┌───┴───┐
 ▼       ▼
SEO     Virality
Agent   Agent
 │         │
 └────┬────┘
      ▼
Decision Engine
      │
 ┌────┴────┐
 ▼         ▼
Approve   Revise
            │
            ▼
      Rewrite Content
            │
            ▼
      Re-Evaluate
```

---

# 🤖 AI Agents

## Head Researcher

### Goal

Discover valuable information related to the requested topic.

### Responsibilities

- Web research
- Trend discovery
- Data gathering
- Fact collection
- Source exploration

### Tools

- Firecrawl Search API

### Example Output

- Industry trends
- Statistics
- Market forecasts
- Expert opinions
- Emerging technologies

---

## Blog Writer

### Goal

Transform research into readable and engaging content.

### Responsibilities

- Create article title
- Generate article structure
- Write content sections
- Create introductions and conclusions
- Improve readability

### Output

Publication-ready blog article.

---

## SEO Analyst

### Goal

Ensure content ranks effectively in search engines.

### Responsibilities

- Keyword optimization
- Heading structure review
- Search intent alignment
- Content quality review

### Output

SEO score and recommendations.

---

## Virality Analyst

### Goal

Determine whether content is likely to attract attention and engagement.

### Responsibilities

- Emotional impact analysis
- Shareability assessment
- Engagement evaluation
- Audience relevance scoring

### Output

Virality score and recommendations.

---

# 🔄 Workflow

## Step 1: Topic Input

User provides a topic.

Example:

```python
topic = "Future of AI in Healthcare"
```

---

## Step 2: Research Phase

The Research Agent searches the internet and collects relevant information.

Example findings:

- AI diagnostics
- Medical imaging advancements
- Clinical decision support systems
- Personalized medicine
- Ethical concerns

---

## Step 3: Blog Generation

The Blog Writer creates a complete article.

Example structure:

```text
Introduction
Current Applications
Emerging Trends
Challenges
Future Outlook
Conclusion
```

---

## Step 4: SEO Evaluation

The SEO Crew evaluates:

- Keywords
- Structure
- Headings
- Readability
- Search intent

---

## Step 5: Virality Evaluation

The Virality Crew evaluates:

- Audience engagement
- Emotional impact
- Shareability
- Social relevance

---

## Step 6: Revision Loop

If scores are too low:

- Content is revised
- Evaluations are rerun
- Quality improves iteratively

---

## Step 7: Final Approval

The final article is returned when quality thresholds are met.

---

# 📂 Project Structure

```text
content-pipeline-agent/
│
├── main.py
├── tools.py
├── seo_crew.py
├── virality_crew.py
├── pyproject.toml
├── .env
├── .gitignore
└── README.md
```

---

# ⚙️ Technologies Used

## AI Frameworks

- CrewAI
- CrewAI Flows

## LLM

- OpenAI GPT Models

## Search

- Firecrawl

## Validation

- Pydantic

## Environment Management

- uv

---

# 🛠 Installation

## Clone Repository

```bash
git clone https://github.com/ghdkim/content-pipeline-agent.git

cd content-pipeline-agent
```

## Install uv

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Verify:

```bash
uv --version
```

## Create Virtual Environment

```bash
uv venv
```

Activate:

### macOS/Linux

```bash
source .venv/bin/activate
```

### Windows

```bash
.venv\Scripts\activate
```

## Install Dependencies

```bash
uv sync
```

---

# 🔑 Environment Variables

Create a `.env` file:

```env
OPENAI_API_KEY=your_openai_api_key

FIRECRAWL_API_KEY=your_firecrawl_api_key
```

---

# ▶️ Running The Project

```bash
uv run python main.py
```

---

# 📊 Example Input

```python
topic = "Future of AI in Healthcare"
```

---

# 📈 Example Output

```text
TITLE:
The Future of AI in Healthcare

SEO SCORE:
91/100

VIRALITY SCORE:
87/100

STATUS:
Approved

CONTENT:
[Full Blog Article]
```

---

# 🔧 Challenges Solved

## Firecrawl SDK Compatibility

Resolved API validation issues caused by SDK version changes.

## Structured Output Validation

Handled Pydantic model parsing between CrewAI outputs and internal application state.

## Agent Collaboration

Built an evaluation pipeline where agents assess and improve each other's work.

## Iterative Quality Control

Implemented automated content revision loops.

---

# 🧠 Skills Demonstrated

This project demonstrates:

- Agentic AI Systems
- Multi-Agent Collaboration
- Workflow Orchestration
- CrewAI Flows
- Prompt Engineering
- LLM Application Development
- Content Automation
- API Integration
- Structured Data Validation
- AI Evaluation Pipelines

---

# 🚀 Future Improvements

Potential future enhancements:

- LinkedIn Post Generator
- X/Twitter Thread Generator
- Newsletter Creation
- Brand Voice Training
- CMS Publishing Integration
- Multi-Language Content
- Image Generation
- Content Calendar Planning
- Analytics Feedback Loops

---

# 💼 Recruiter Takeaway

This project showcases the ability to:

- Design agentic AI workflows
- Build production-style multi-agent systems
- Integrate external APIs
- Implement evaluation pipelines
- Develop autonomous content-generation systems
- Work with structured LLM outputs

Rather than simply calling an LLM once, this project orchestrates multiple specialized AI agents that collaborate, critique, and improve content through a controlled workflow.

---

# 👨‍💻 Author

**Gihyun Derek Kim**

MS Applied Data Analytics  
Boston University

Interests:

- Agentic AI
- Multi-Agent Systems
- Machine Learning
- Data Science
- Workflow Automation
- AI Product Development
