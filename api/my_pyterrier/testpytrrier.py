import os
import re
import pyterrier as pt

if not pt.started():
    pt.init()

# Documents
docs = [
    {"docno": "1", "text": "Prayer is the second pillar of Islam."},
    {"docno": "2", "text": "Muslims must perform prayer five times a day."},
    {"docno": "3", "text": "Fasting during Ramadan is a great act of worship."},
    {"docno": "4", "text": "Zakat is the third pillar of Islam."},
    {"docno": "5", "text": "Hajj is the pilgrimage to Mecca."}
]

# Indexing
index_path = "E:/bacil/pyterrier_iindndex"
indexer = pt.IterDictIndexer(index_path, overwrite=True)
index_ref = indexer.index(docs)

print("Indexing complete!")

# Load the index
index = pt.IndexFactory.of(index_ref)

# Create retriever
bm25 = pt.terrier.Retriever(index)

# Query (with cleaning)
query = "What is the second pillar of Islam?"
query = re.sub(r'[^\w\s]', '', query)  # remove punctuation

# Perform search
results = bm25.search(query)

# Display
print("\n🔍 Search results for query:", query)
print(results[["docno", "score"]])
