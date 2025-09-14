import csv
import json

# Use the absolute path to the CSV file
#scarp/bayenat
csv_file_path = 'scarp/bayenat/data_baynet.csv'
json_file_path = 'scarp/bayenat/data_baynet.json'

# Read the CSV file and convert it to a list of dictionaries
data = []
with open(csv_file_path, mode='r', encoding='utf-8') as csv_file:
    csv_reader = csv.DictReader(csv_file)
    for row in csv_reader:
        data.append(row)

# Write the list of dictionaries to a JSON file
with open(json_file_path, mode='w', encoding='utf-8') as json_file:
    json.dump(data, json_file, ensure_ascii=False, indent=4)

print(f"Data successfully converted from {csv_file_path} to {json_file_path}")