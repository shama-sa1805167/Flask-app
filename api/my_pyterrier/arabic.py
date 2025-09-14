import pyterrier as pt
import json
import pandas as pd

# Start PyTerrier if it's not already started
if not pt.java.started():
    pt.java.init()

# Load the data from the JSON file
with open('E:/bacil/project25/scarp/islamOnline/scraped_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Prepare the documents (using 'main question' as the question text and 'answer detailed' as the answer text)
documents = []
for doc in data:
    # Ensuring 'docno' and 'text' are strings
    docno = str(doc.get('docno', ''))  # Default to empty string if docno is missing
    text = str(doc.get('main question', '')) + " " + str(doc.get('answer detailed', ''))
    
    # Appending sanitized data to documents list
    documents.append({
        "docno": docno, 
        "text": text
    })

# Convert the documents to a DataFrame
df = pd.DataFrame(documents)

# Check the first few rows of the dataframe to ensure everything is correct
print(df.head())

# Specify where to store the index
index_ref = pt.terrier.IterDictIndexer('E:/bacil/project25/my_pyterrier/arr')  # Folder where the index will be saved

# Create the index from the documents
index_ref.index(df.to_dict(orient='records'))

# Print the index location
print(f"Index created at: {index_ref}")
