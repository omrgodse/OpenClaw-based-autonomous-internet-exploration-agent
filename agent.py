import os
import sys
import json
import asyncio
from typing import List, Dict, Optional, Callable
from openai import OpenAI
from typing import List, Dict, Optional, Callable
from pydantic import BaseModel
from openai import OpenAI

class Fact(BaseModel):
    source_url: str
    content: str
    category: str

class SearchResult(BaseModel):
    title: str
    url: str

class MemoryState(BaseModel):
    founder_name: str = ""
    query: str = ""
    visited_urls: List[str] = []
    discovered_links: Dict[str, str] = {}
    facts: List[Fact] = []
    search_results: List[SearchResult] = []
    search_queries_attempted: List[str] = []
    summary: str = ""
    next_step: str = "searching"

class MemoryManager:
    def __init__(self, filename: str):
        self.filename = filename
        self.state = MemoryState()
        self.load()

    def load(self):
        if os.path.exists(self.filename):
            try:
                with open(self.filename, 'r') as f:
                    data = json.load(f)
                    self.state = MemoryState(**data)
            except Exception as e:
                print(f"Error loading memory: {e}")

    def save(self):
        with open(self.filename, 'w') as f:
            json.dump(self.state.model_dump(), f, indent=2)

    def add_fact(self, url: str, content: str, category: str):
        self.state.facts.append(Fact(source_url=url, content=content, category=category))
        self.save()

    def add_search_query(self, query: str):
        if query not in self.state.search_queries_attempted:
            self.state.search_queries_attempted.append(query)
            self.save()

    def mark_url_visited(self, url: str):
        if url not in self.state.visited_urls:
            self.state.visited_urls.append(url)
            self.save()

    def add_discovered_links(self, links: Dict[str, str]):
        self.state.discovered_links.update(links)
        self.save()

    def add_search_results(self, results: List[Dict]):
        for r in results:
            self.state.search_results.append(SearchResult(title=r['title'], url=r['href']))
        self.save()

class ResearchAgent:
    def __init__(self, founder_name: str, on_log: Optional[Callable[[str], None]] = None):
        if not api_key:
            raise ValueError("API Key not found.")
        
        self.client = OpenAI(api_key=api_key, base_url=base_url)
        self.founder_name = founder_name
        self.memory = MemoryManager(f"{founder_name.replace(' ', '_')}_memory.json")
        self.memory.state.founder_name = founder_name
        self.memory.state.query = f"Research founder/CEO {founder_name}"
        self.memory.save()
        self.on_log = on_log
        self.model_main = model_main
        self.model_mini = model_mini
        self.is_running = False

    async def log(self, message: str):
        print(message)
        if self.on_log:
            if asyncio.iscoroutinefunction(self.on_log):
                await self.on_log(message)
            else:
                self.on_log(message)

    async def run(self, max_iterations: int = 15):
        self.is_running = True
        await self.log(f"--- Starting autonomous research for {self.founder_name} ---")

        for i in range(max_iterations):
            if not self.is_running:
                break
            
            await self.log(f"\n[Iteration {i+1}/{max_iterations}]")
            
            context = f"""
            Current Research Topic: {self.founder_name}
            Visited URLs: {self.memory.state.visited_urls}
            Discovered Links (Potentially useful): {self.memory.state.discovered_links}
            Current Facts: {[f.content for f in self.memory.state.facts]}
            Search Queries Attempted: {self.memory.state.search_queries_attempted}
            
            Current Findings:
            {self.memory.state.summary}
            """

            prompt = f"""
            You are an autonomous research agent. Your goal is to gather comprehensive information about {self.founder_name}.
            Based on the current context, decide the next step.
            Available actions:
            1. SEARCH: Provide a search query to find more info.
            2. BROWSE: Provide a URL from search results or Discovered Links to read in detail.
            3. SUMMARIZE: If you have enough info, generate the final report.

            Current Context:
            {context}

            Respond in the following format:
            ACTION: [SEARCH/BROWSE/SUMMARIZE]
            PARAMETER: [search query OR url OR "none"]
            """

            response = self.client.chat.completions.create(
                model=self.model_main,
                messages=[{"role": "system", "content": "You are a professional research agent."}, {"role": "user", "content": prompt}]
            )
            
            decision = response.choices[0].message.content
            await self.log(f"Agent Decision: {decision}")

            if "ACTION: SEARCH" in decision:
                try:
                    query = decision.split("PARAMETER:")[1].strip()
                    self.memory.add_search_query(query)
                    results = perform_search(query)
                    await self.log(f"Found {len(results)} search results.")
                    self.memory.add_search_results(results)
                except Exception as e:
                    await self.log(f"Error in SEARCH: {str(e)}")

            elif "ACTION: BROWSE" in decision:
                try:
                    url = decision.split("PARAMETER:")[1].strip()
                    if url in self.memory.state.visited_urls:
                        await self.log(f"Already visited {url}. Skipping.")
                        if url in self.memory.state.discovered_links:
                            del self.memory.state.discovered_links[url]
                            self.memory.save()
                        continue
                    
                    data = browse_url(url)
                    self.memory.mark_url_visited(url)
                    if url in self.memory.state.discovered_links:
                        del self.memory.state.discovered_links[url]
                    
                    content = data["content"]
                    links = data["links"]
                    
                    if links:
                        self.memory.add_discovered_links(links)
                        await self.log(f"Discovered {len(links)} new links from {url}.")
                    
                    if content:
                        fact_prompt = f"""
                        Extract key facts about {self.founder_name} from the following text. 
                        Focus on:
                        1. Background (Education, early life)
                        2. Professional History (Roles, companies founded, leadership positions)
                        3. Achievements (Awards, successful exits, major projects)
                        4. Impact (Influence on industry, philanthropy)

                        Categorize them into 'Background', 'Leadership', 'Achievements', or 'Impact'.
                        Return a list of facts in format: [Category]: [Fact Content]
                        Each fact should be a complete sentence. Skip generic or irrelevant information.
                        
                        Text:
                        {content[:5000]} 
                        """
                        fact_response = self.client.chat.completions.create(
                            model=self.model_mini,
                            messages=[{"role": "user", "content": fact_prompt}]
                        )
                        
                        extracted_facts = fact_response.choices[0].message.content.split("\n")
                        count = 0
                        for line in extracted_facts:
                            if ":" in line:
                                parts = line.split(":", 1)
                                if len(parts) == 2:
                                    cat, fact = parts
                                    fact_content = fact.strip()
                                    if not any(f.content.lower() == fact_content.lower() for f in self.memory.state.facts):
                                        self.memory.add_fact(url, fact_content, cat.strip())
                                        count += 1
                        await self.log(f"Extracted {count} new facts from {url}.")
                except Exception as e:
                    await self.log(f"Error in BROWSE: {str(e)}")

            elif "ACTION: SUMMARIZE" in decision:
                await self.log("Finalizing research report...")
                report_prompt = f"""
                Generate a structured professional report for {self.founder_name} based on these facts:
                {[{'cat': f.category, 'fact': f.content} for f in self.memory.state.facts]}
                
                The report should be in Markdown and include sections: Background, Leadership History, Key Milestones, and Professional Impact.
                """
                report_response = self.client.chat.completions.create(
                    model=self.model_main,
                    messages=[{"role": "user", "content": report_prompt}]
                )
                report = report_response.choices[0].message.content
                self.memory.state.summary = report
                self.memory.state.next_step = "finished"
                self.memory.save()
                await self.log("\n--- FINAL RESEARCH REPORT ---")
                await self.log(report)
                break

        self.is_running = False
        await self.log("\nResearch complete.")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python agent.py '[Founder/CEO Name]'")
    else:
        name = sys.argv[1]
        agent = ResearchAgent(name)
        asyncio.run(agent.run())
