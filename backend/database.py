import psycopg2

def get_connection():
    return psycopg2.connect(
        host="localhost",
        database="vehicle_analytics",
        user="vehicle_user",
        password="vehicle_pass",
        port="5432"
    )

if __name__ == "__main__":
    try:
        conn = get_connection()
        print("PostgreSQL connected successfully!")
        conn.close()
    except Exception as e:
        print("Database connection failed:", e)