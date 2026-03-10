import os
import google.generativeai as genai

print("API key loaded:", bool(os.getenv("GOOGLE_API_KEY")))

genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

models = genai.list_models()

for m in models:
    print(m.name, m.supported_generation_methods)
