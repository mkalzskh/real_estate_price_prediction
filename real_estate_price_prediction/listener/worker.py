import time

import psycopg

from backend.vault import database_url

DB = database_url()


def run():
    while True:
        try:
            with psycopg.connect(DB, autocommit=True) as conn:
                conn.execute("LISTEN prediction_events")
                print("Listener subscribed to prediction_events (DB from Vault)", flush=True)
                for notification in conn.notifies(timeout=30):
                    print("Получено событие:", notification.payload, flush=True)
        except Exception as exc:  # noqa: BLE001
            print(f"Listener error: {exc}; reconnect in 5 sec", flush=True)
            time.sleep(5)


if __name__ == "__main__":
    run()
