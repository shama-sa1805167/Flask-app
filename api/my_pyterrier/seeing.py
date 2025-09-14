import pyterrier as pt
import pandas as pd

if not pt.started():
    pt.init()

# Load the index
index = pt.IndexFactory.of("E:/bacil/project25/my_pyterrier/ar_index")

# Get document metadata
meta = index.getMetaIndex()

# Retrieve all document IDs
doc_ids = range(index.getCollectionStatistics().getNumberOfDocuments())

# Extract data into a DataFrame
docs = pd.DataFrame({
    "docno": [meta.getItem("docno", docid) for docid in doc_ids],
    "text": [meta.getItem("text", docid) for docid in doc_ids]  # Adjust field names based on your index
})

# Display first few rows
print(docs.head())
