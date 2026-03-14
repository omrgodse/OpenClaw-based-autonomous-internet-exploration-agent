import requests
from bs4 import BeautifulSoup
from typing import Optional, Dict, Any

def browse_url(url: str) -> Dict[str, Any]:
    """
    Fetches the content of a URL and extracts the main text and links.
    """
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Extract links
        links = []
        for a in soup.find_all('a', href=True):
            href = a['href']
            # Basic filtering for useful links (absolute or relative, avoiding anchors and common noise)
            if href.startswith('http') or (href.startswith('/') and not href.startswith('//')):
                if not any(noise in href.lower() for noise in ['facebook.com', 'twitter.com', 'linkedin.com', 'privacy', 'tos', 'terms']):
                    links.append({
                        "text": a.get_text().strip(),
                        "url": requests.compat.urljoin(url, href)
                    })

        # Remove script and style elements for text extraction
        for script_or_style in soup(["script", "style"]):
            script_or_style.decompose()

        # Get text
        text = soup.get_text()

        # Break into lines and remove leading/trailing whitespace
        lines = (line.strip() for line in text.splitlines())
        # Break multi-headlines into a line each
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        # Drop blank lines
        text = '\n'.join(chunk for chunk in chunks if chunk)

        return {
            "content": text,
            "links": links[:20]  # Limit to first 20 interesting links
        }
    except Exception as e:
        print(f"Error browsing {url}: {e}")
        return {"content": None, "links": []}

if __name__ == "__main__":
    import sys
    target_url = sys.argv[1] if len(sys.argv) > 1 else "https://en.wikipedia.org/wiki/OpenClaw"
    print(f"Browsing: {target_url}")
    data = browse_url(target_url)
    if data["content"]:
        print(f"Content length: {len(data['content'])}")
        print(data["content"][:500] + "...")
        print(f"\nFound {len(data['links'])} links.")
        for link in data['links'][:5]:
            print(f"- {link['text']}: {link['url']}")
    else:
        print("Failed to retrieve content.")
