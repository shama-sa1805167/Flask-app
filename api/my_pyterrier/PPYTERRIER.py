import os
import pandas as pd
import pyterrier as pt
import string
# Initialize PyTerrier
if not pt.started():
    pt.init()

# Sample documents
docs = [
    {"docno": "0", "text": "What is prayer? Prayer is an obligatory act of worship."},
    {"docno": "1", "text": "How do I pray? A Muslim should perform prayer five times a day."},
    {"docno": "2", "text": "When should I perform prayer? Prayer should be performed at specific times."}
]

# Create index directory
index_dir = "E:/bacil/indexdir"
os.makedirs(index_dir, exist_ok=True)

# Indexing
indexer = pt.IterDictIndexer(index_dir)
indexer.index(docs)

print("Indexing complete")

# Load the index
index = pt.IndexFactory.of(index_dir)

# Create searcher
searcher = pt.BatchRetrieve(index, wmodel="BM25")

# Prepare the query properly as a DataFrame
query = "What is prayer?"
query = query.translate(str.maketrans('', '', string.punctuation))  # Remove ?, ., etc.
query_df = pd.DataFrame([{"qid": "1", "query": query}])

# Perform the search
results = searcher.transform(query_df)

# Display the results
print("\nSearch results:")
for idx, row in results.iterrows():
    docno = row["docno"]
    # Get the document text manually from the docs
    text = next((doc["text"] for doc in docs if doc["docno"] == docno), "[Text not found]")
    print(f"Document ID: {docno} - Score: {row['score']}\nText: {text}\n")
