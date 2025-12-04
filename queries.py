
import os
from cassandra.cluster import Cluster
from cassandra.auth import PlainTextAuthProvider
from cassandra.query import SimpleStatement

# ---------------- CONFIG: عدّلي القيم هنا ----------------
SECURE_CONNECT_BUNDLE = "/path/to/secure-connect-yourdb.zip"   # مسار ملف secure connect bundle من Astra
ASTRA_TOKEN = "AstraCS:NrbLBZsvsLIUCfHhrXREdmYz:f44cdc580140ea6238e850536f50dc1023e53db4628656f25d50abc607d5d828"                         # ضع التوكن هنا (password)
KEYSPACE = "mykeyspace"                                       # اسم الـ keyspace الذي تريدينه
REPLICATION = "{'class': 'SimpleStrategy', 'replication_factor': '1'}"  # عدّلي إذا احتجتي
# --------------------------------------------------------

def create_session(bundle_path: str, token: str):
    if not os.path.exists(bundle_path):
        raise FileNotFoundError(f"secure connect bundle not found: {bundle_path}")

    auth_provider = PlainTextAuthProvider(username="token", password=token)
    cluster = Cluster(cloud={'secure_connect_bundle': bundle_path}, auth_provider=auth_provider)
    session = cluster.connect()
    return cluster, session

def execute_cql(session, cql: str):
    """
    نفّذ CQL statement مع طباعة الأخطاء إن وُجدت.
    يستخدم SimpleStatement لتفادي مشاكل الوقت.
    """
    try:
        stmt = SimpleStatement(cql)
        session.execute(stmt)
        print("✔ Executed CQL:\n", cql.splitlines()[0] + " ...")
    except Exception as e:
        print("✖ Error executing CQL:\n", cql)
        print("  ->", repr(e))

def main():
    print("Starting - will connect to Astra using secure bundle and token...")
    try:
        cluster, session = create_session(SECURE_CONNECT_BUNDLE, ASTRA_TOKEN)
    except Exception as e:
        print("Failed to create session:", repr(e))
        return

    try:
        # 1) إنشاء keyspace إذا لم يكن موجوداً
        cql_create_keyspace = f"""
        CREATE KEYSPACE IF NOT EXISTS {KEYSPACE}
        WITH replication = {REPLICATION};
        """
        execute_cql(session, cql_create_keyspace)

        # التبديل إلى keyspace
        try:
            session.set_keyspace(KEYSPACE)
            print(f"Using keyspace: {KEYSPACE}")
        except Exception as e:
            # في بعض إصدارات driver قد يحتاج reconnect
            print("Warning: could not set keyspace with set_keyspace():", repr(e))
            # محاولة الارتباط بالمفتاح الجديد عبر إعادة الاتصال
            session.shutdown()
            cluster.shutdown()
            cluster = Cluster(cloud={'secure_connect_bundle': SECURE_CONNECT_BUNDLE},
                              auth_provider=PlainTextAuthProvider(username="token", password=ASTRA_TOKEN))
            session = cluster.connect(KEYSPACE)
            print("Reconnected and using keyspace.")

        # 2) CREATE TABLE Restaurant
        cql_create_restaurant = """
        CREATE TABLE IF NOT EXISTS Restaurant (
         id INT,
         Name VARCHAR,
         borough VARCHAR,
         BuildingNum VARCHAR,
         Street VARCHAR,
         ZipCode INT,
         Phone text,
         CuisineType VARCHAR,
         PRIMARY KEY ( id )
        );
        """
        execute_cql(session, cql_create_restaurant)

        # 3) CREATE INDEX on CuisineType
        cql_index_restaurant = """
        CREATE INDEX IF NOT EXISTS fk_Restaurant_cuisine ON Restaurant ( CuisineType );
        """
        execute_cql(session, cql_index_restaurant)

        # 4) CREATE TABLE Inspection
        cql_create_inspection = """
        CREATE TABLE IF NOT EXISTS Inspection (
         idRestaurant INT,
         InspectionDate date,
         ViolationCode VARCHAR,
         ViolationDescription VARCHAR,
         CriticalFlag VARCHAR,
         Score INT,
         GRADE VARCHAR,
         PRIMARY KEY ( idRestaurant, InspectionDate )
        );
        """
        execute_cql(session, cql_create_inspection)

        # 5) CREATE INDEX on Grade
        cql_index_inspection = """
        CREATE INDEX IF NOT EXISTS fk_Inspection_Restaurant ON Inspection ( Grade );
        """
        execute_cql(session, cql_index_inspection)

        print("\nAll statements executed. Tables and indexes should now exist in keyspace:", KEYSPACE)

    finally:
        # اغلاق الجلسة والكلستر
        try:
            session.shutdown()
        except:
            pass
        try:
            cluster.shutdown()
        except:
            pass
        print("Connection closed.")

if __name__ == "__main__":
    main()
