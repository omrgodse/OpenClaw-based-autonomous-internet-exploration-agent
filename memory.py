from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
import json
import os

class Fact(BaseModel):
    source_url: str
    content: str
    category: str  # e.g., "Background", "Achievements", "Role"

class MemoryState(BaseModel):
    query: str
    founder_name: str
    visited_urls: List[str] = Field(default_factory=list)
    discovered_links: Dict[str, str] = Field(default_factory=dict) # URL -> Text/Context
    facts: List[Fact] = Field(default_factory=list)
    summary: str = ""
    next_step: str = "search" # "search", "browse", "summarize", "finished"
    search_queries_attempted: List[str] = Field(default_factory=list)

class MemoryManager:
    def __init__(self, filepath: str = "memory.json"):
        self.filepath = filepath
        self.state = MemoryState(query="", founder_name="")

    def load(self):
        if os.path.exists(self.filepath):
            with open(self.filepath, 'r') as f:
                self.state = MemoryState(**json.load(f))
        return self.state

    def save(self):
        with open(self.filepath, 'w') as f:
            json.dump(self.state.model_dump(), f, indent=4)

    def add_fact(self, source_url: str, content: str, category: str):
        fact = Fact(source_url=source_url, content=content, category=category)
        self.state.facts.append(fact)
        self.save()

    def mark_url_visited(self, url: str):
        if url not in self.state.visited_urls:
            self.state.visited_urls.append(url)
            self.save()

    def add_search_query(self, query: str):
        if query not in self.state.search_queries_attempted:
            self.state.search_queries_attempted.append(query)
            self.save()

    def add_discovered_links(self, links: List[Dict[str, str]]):
        for link in links:
            url = link['url']
            text = link['text']
            if url not in self.state.visited_urls and url not in self.state.discovered_links:
                self.state.discovered_links[url] = text
        self.save()
