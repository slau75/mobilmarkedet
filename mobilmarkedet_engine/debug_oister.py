import requests
from bs4 import BeautifulSoup

url = "https://www.oister.dk/mobilabonnement/"
headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Mobilmarkedet-Bot/1.0'}

print(f"Fetching {url}...")
res = requests.get(url, headers=headers)
print(f"Status: {res.status_code}")
print(f"Length: {len(res.content)}")

if "product-card" in res.text:
    print("FOUND 'product-card' in text!")
else:
    print("NOT FOUND 'product-card' in text.")

with open(r"c:\Users\steff\.gemini\antigravity\scratch\oister.html", "wb") as f:
    f.write(res.content)
print("Saved oister.html")
    
# Check for other potential classes
soup = BeautifulSoup(res.content, 'html.parser')
divs = soup.find_all('div')
print(f"Total divs: {len(divs)}")

# Sample classes
classes = set()
for d in divs:
    if d.get('class'):
        for c in d.get('class'):
            classes.add(c)
            
print("Sample classes found:", list(classes)[:20])
