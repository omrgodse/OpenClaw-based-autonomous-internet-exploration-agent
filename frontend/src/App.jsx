import React, { useState, useEffect, useRef } from 'react';
import './index.css';

const API_BASE = 'http://localhost:8000';

function App() {
  const [founderName, setFounderName] = useState('');
  const [identifier, setIdentifier] = useState(null);
  const [logs, setLogs] = useState([]);
  const [facts, setFacts] = useState([]);
  const [searchResults, setSearchResults] = useState([]);
  const [summary, setSummary] = useState('');
  const [isRunning, setIsRunning] = useState(false);
  const logsEndRef = useRef(null);

  const scrollToBottom = () => {
    logsEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [logs]);

  useEffect(() => {
    let interval;
    if (identifier && isRunning) {
      interval = setInterval(async () => {
        try {
          const res = await fetch(`${API_BASE}/research/status/${identifier}`);
          const data = await res.json();
          if (data.status === 'ok' || data.is_running !== undefined) {
            setLogs(data.logs || []);
            setFacts(data.facts || []);
            setSearchResults(data.search_results || []);
            setSummary(data.summary || '');
            setIsRunning(data.is_running);
            if (!data.is_running && data.summary) {
              clearInterval(interval);
            }
          }
        } catch (err) {
          console.error("Polling error:", err);
        }
      }, 2000);
    }
    return () => clearInterval(interval);
  }, [identifier, isRunning]);

  const handleStart = async () => {
    if (!founderName) return;
    
    setLogs(['Initiating research...']);
    setFacts([]);
    setSearchResults([]);
    setSummary('');
    setIsRunning(true);

    try {
      const res = await fetch(`${API_BASE}/research/start`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ founder_name: founderName })
      });
      const data = await res.json();
      if (data.status === 'started') {
        setIdentifier(data.identifier);
      } else {
        setLogs([`Error: ${data.message}`]);
        setIsRunning(false);
      }
    } catch (err) {
      setLogs([`Connection Error: ${err.message}`]);
      setIsRunning(false);
    }
  };

  return (
    <div className="app-container">
      <header className="header">
        <h1>Autonomous Researcher</h1>
        <p>AI-Powered Insight Engine for Visionary Founders</p>
      </header>

      <section className="search-section">
        <input 
          type="text" 
          placeholder="Enter Founder/CEO Name (e.g. Jensen Huang)" 
          value={founderName}
          onChange={(e) => setFounderName(e.target.value)}
          onKeyPress={(e) => e.key === 'Enter' && !isRunning && handleStart()}
        />
        <button onClick={handleStart} disabled={isRunning || !founderName}>
          {isRunning ? 'Researching...' : 'Start Research'}
        </button>
      </section>

      <div className="dashboard">
        <div className="card logs-card">
          <h2>
            Agent Logs
            {isRunning && <span className="status-badge pulse">Active</span>}
          </h2>
          <div className="logs-container">
            {logs.map((log, i) => (
              <div key={i} className={`log-entry ${i === logs.length - 1 ? 'new' : ''}`}>
                {log}
              </div>
            ))}
            <div ref={logsEndRef} />
          </div>
        </div>

        <div className="card results-card">
          <h2>Research Findings</h2>
          
          {summary && (
            <div className="section-group">
              <h3 className="section-title">Final Report</h3>
              <div className="summary-container report-view">
                <div dangerouslySetInnerHTML={{ __html: summary.replace(/\n/g, '<br/>') }} />
              </div>
            </div>
          )}

          {(facts.length > 0 || isRunning) && (
            <div className="section-group">
              <h3 className="section-title">Extracted Facts</h3>
              <div className="facts-list">
                {facts.length > 0 ? facts.map((fact, i) => (
                  <div key={i} className="fact-item">
                    <div className="fact-category">{fact.category}</div>
                    <div className="fact-content">{fact.content}</div>
                  </div>
                )) : isRunning && <p className="loading-text">Extracting insights from sources...</p>}
              </div>
            </div>
          )}

          {(searchResults.length > 0 || isRunning) && (
            <div className="section-group">
              <h3 className="section-title">Source Explorations</h3>
              <div className="search-results-list">
                {searchResults.length > 0 ? searchResults.map((res, i) => (
                  <a key={i} href={res.url} target="_blank" rel="noopener noreferrer" className="search-result-item">
                    <div className="res-title">{res.title}</div>
                    <div className="res-url">{res.url}</div>
                  </a>
                )) : isRunning && <p className="loading-text">Exploring the web...</p>}
              </div>
            </div>
          )}

          {!isRunning && !facts.length && !searchResults.length && !summary && (
            <p className="empty-state">No data yet. Start a search to see findings here.</p>
          )}
        </div>
      </div>
    </div>
  );
}

export default App;
