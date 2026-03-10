from langchain_community.document_loaders import CSVLoader

loader = CSVLoader(file_path='Social_Network_Ads.csv')

docs = loader.load()

print(len(docs))
print(docs[1])    # docs[0] -> first row and so on.



# https://docs.langchain.com/oss/python/langchain/overview