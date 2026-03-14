---
name: Autonomous Founder Researcher
description: An autonomous agent that researches founders and CEOs using web search and browsing.
---

# Autonomous Founder Researcher

This skill enables the agent to autonomously research a founder or CEO by browsing sources, following links, and maintaining a memory of findings.

## Capabilities
- **Web Search**: Uses DuckDuckGo to find relevant sources.
- **Link Following**: Browses and extracts content from discovered URLs.
- **Memory**: Maintains a list of visited URLs and extracted facts.
- **Structured Output**: Generates a professional markdown report.

## Usage

To use this skill, run the `agent.py` script with the name of the person you want to research:

```bash
python agent.py "Peter Steinberger"
```

## Internal Workflow
The agent operates in an autonomous loop powered by an LLM (GPT-4o):
1. **Decision**: Based on current memory, the agent decides to SEARCH, BROWSE, or SUMMARIZE.
2. **Action**: Executes the search or fetches content from a URL.
3. **Extraction**: Uses a smaller model (GPT-4o-mini) to extract categorized facts from retrieved text.
4. **Memory Update**: Saves facts and visited links to a JSON state file.
5. **Termination**: Once sufficient information is gathered, it generates the final report.
