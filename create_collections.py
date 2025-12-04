from my_connect import db  # استورد db من my_connect.py
from astrapy.info import CollectionDefinition

# إنشاء Collection للـ Restaurants
restaurants = db.create_collection(
    "Restaurant",
    definition=CollectionDefinition()
)

# إنشاء Collection للـ Inspections
inspections = db.create_collection(
    "Inspection",
    definition=CollectionDefinition()
)

print("Collections created!")
