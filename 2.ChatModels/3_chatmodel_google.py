from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv


load_dotenv()

model = ChatGoogleGenerativeAI(model="models/gemini-2.5-flash")


result = model.invoke('Give me a 5 lines poem on cricket')

print(result.content)


# python .\2.ChatModels\3_chatmodel_google.py
# .\venv\Scripts\activate
