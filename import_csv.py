import os

import os

folder = r"C:\Users\UserPC-AR\Desktop\Tp6Bigdata\restaurants"
print(os.path.exists(folder))

print(os.listdir(folder))

import csv
from my_connect import db

def clean_row(row):
    # إزالة الأعمدة الفارغة
    return {k: v for k, v in row.items() if k.strip() != ''}

def import_csv_to_collection(file_path, collection, batch_size=500):
    batch = []
    with open(file_path, newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            clean = clean_row(row)
            if clean:
                batch.append(clean)
            # إذا وصلنا لحجم الدفعة نرفعها دفعة واحدة
            if len(batch) >= batch_size:
                collection.insert_many(batch)
                batch = []
        # رفع أي بيانات متبقية
        if batch:
            collection.insert_many(batch)
    print(f"Data imported successfully from {file_path}!")

restaurants = db.get_collection("Restaurant")
inspections = db.get_collection("Inspection")

import_csv_to_collection(r"C:\Users\UserPC-AR\Desktop\Tp6Bigdata\restaurants\restaurants.csv", restaurants)
import_csv_to_collection(r"C:\Users\UserPC-AR\Desktop\Tp6Bigdata\restaurants\restaurants_inspections.csv", inspections)