from astrapy import DataAPIClient
from astrapy.info import CollectionDefinition

# -----------------------------
# ضع هنا قيمك الحقيقية
# -----------------------------
DB_ID = "https://92395df7-608a-437c-8646-6f3619dce3cc-us-east-2.apps.astra.datastax.com"
APP_TOKEN = "AstraCS:NrbLBZsvsLIUCfHhrXREdmYz:f44cdc580140ea6238e850536f50dc1023e53db4628656f25d50abc607d5d828"

# إنشاء عميل الاتصال
client = DataAPIClient()

try:
    # محاولة الاتصال بالداتابيز
    db = client.get_database(DB_ID, token=APP_TOKEN)
    
    # تجربة بسيطة: استعراض الـ Collections الموجودة
    existing_collections = db.list_collections()
    print("Connected OK! Existing collections:", existing_collections)

except Exception as e:
    print("Failed to connect to Astra DB.")
    print("Error:", e)
    db = None  # لتجنب استخدام db غير معرف لاحقًا
