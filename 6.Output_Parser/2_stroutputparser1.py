# Now using String Output Parser:

from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser

load_dotenv()

model = ChatGoogleGenerativeAI(model="models/gemini-2.5-flash")

# 1st Prompt -> detaile report
template1 = PromptTemplate(
    template='Write a detailed reporton {topic}',
    input_variables=['topic']
)

# 2nd Prompt -> Summary
template2 = PromptTemplate(
    template='Write a 5 line summary on the following text. /n {text}',
    input_variables=['text']
)

parser = StrOutputParser()

chain = template1 | model | parser | template2 | model | parser

# Here Parser will remove all the unnecessary files and will give us the require text.

result = chain.invoke({'topic': 'Amad Diallo'})

print(result)