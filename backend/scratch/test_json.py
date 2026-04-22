import json
try:
    json.loads("")
except Exception as e:
    print(f"Empty string: {e}")

try:
    json.loads("http://localhost:3000")
except Exception as e:
    print(f"URL string: {e}")
