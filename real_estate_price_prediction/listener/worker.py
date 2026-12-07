import os, time
import psycopg

DB = os.getenv("DATABASE_URL", "postgresql://realestate:realestate@localhost:5432/realestate")

def run():
    while True:
        try:
            with psycopg.connect(DB, autocommit=True) as conn:
                conn.execute("LISTEN prediction_events")
                print("Listener subscribed to prediction_events", flush=True)
                # psycopg 3 exposes notifications as an iterator; timeout allows
                # periodic wake-ups so the process can be stopped cleanly.
                for notification in conn.notifies(timeout=30):
                    print("Получено событие:", notification.payload, flush=True)
        except Exception as exc:
            print(f"Listener error: {exc}; reconnect in 5 sec", flush=True)
            time.sleep(5)

if __name__ == "__main__":
    run()
