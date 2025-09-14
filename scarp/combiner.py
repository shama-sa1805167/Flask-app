import json

# List of input file paths
input_files = [
    "E:/bacil/project25/scarp/bayanelislam/data_bayanelislam.json",
    "E:/bacil/project25/scarp/bayenat/data_baynet.json",
    "E:/bacil/project25/scarp/hosenalislam/qa_data.json",
    "E:/bacil/project25/scarp/islamOnline/scraped_data.json"
]

combined_data = []
doc_counter = 1

# Loop through each file and load its content
for file_path in input_files:
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        for item in data:
            item["docno"] = str(doc_counter)
            combined_data.append(item)
            doc_counter += 1

        print(f" Merged: {file_path} ({len(data)} items)")

    except Exception as e:
        print(f" Failed to process {file_path}: {e}")

# Save combined data to a new JSON file
output_file = "E:/bacil/project25/scarp/combined_dataset.json"
with open(output_file, "w", encoding="utf-8") as f:
    json.dump(combined_data, f, ensure_ascii=False, indent=4)

print(f"\n📄 All datasets combined into: {output_file}")
print(f" Total documents: {len(combined_data)}")
