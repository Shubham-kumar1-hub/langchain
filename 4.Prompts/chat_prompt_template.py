from langchain_core.prompts import ChatPromptTemplate
from langchain_core.messages import SystemMessage, HumanMessage

chat_template = ChatPromptTemplate([
    ('system', 'you are a helpful {domain} expert'),
    ('human', 'Expalin in simple terms, what is {topic}')
    # SystemMessage(content='you are a helpful {domain} expert'),
    # HumanMessage(content='Expalin in simple terms, what is {topic}')
])

prompt = chat_template.invoke({'domain':'football', 'topic':'Ronaldo'})

print(prompt)
