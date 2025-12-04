from astrapy import DataAPIClient
import csv

# 1️⃣ إعداد الاتصال
API_TOKEN = "AstraCS:NrbLBZsvsLIUCfHhrXREdmYz:f44cdc580140ea6238e850536f50dc1023e53db4628656f25d50abc607d5d828"  # حط التوكن هنا
API_ENDPOINT = "https://92395df7-608a-437c-8646-6f3619dce3cc-us-east-2.apps.astra.datastax.com"  # استبدل بالـ endpoint حقك

client = DataAPIClient(API_TOKEN)
db = client.get_database_by_api_endpoint(API_ENDPOINT)

# تأكد من الاتصال
print("Connected to Astra DB!")
print("Existing collections:", db.list_collection_names())

# 2️⃣ إنشاء Collections (Tables)
if "Restaurant" not in db.list_collection_names():
    db.create_collection("Restaurant")
if "Inspection" not in db.list_collection_names():
    db.create_collection("Inspection")
print("Collections created!")

restaurants = db.get_collection("Restaurant")
inspections = db.get_collection("Inspection")
def import_csv_to_collection(file_path, collection, batch_size=5000):
    batch = []
    with open(file_path, newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            clean_row = {k: v for k, v in row.items() if k.strip() != ''}
            if clean_row:
                batch.append(clean_row)
            if len(batch) >= batch_size:
                collection.insert_many(batch, request_timeout_ms=60000)
                batch = []
        if batch:
            collection.insert_many(batch, request_timeout_ms=60000)
    print(f"Data imported successfully from {file_path}!")

# 4️⃣ مثال على رفع البيانات من مجلد 'restaurants'
import_csv_to_collection(r"restaurants\restaurants.csv", restaurants)
import_csv_to_collection(r"restaurants\restaurants_inspections.csv", inspections)

print("All done! ✅")
