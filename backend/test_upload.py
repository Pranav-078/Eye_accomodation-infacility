import requests
p = r"C:\Users\NAMRATA\Downloads\test.jpg.jpeg"  # replace with any sample file
url = "http://127.0.0.1:5000/upload"
with open(p, "rb") as f:
    r = requests.post(url, files={"file": f})
print(r.status_code)
print(r.text)
