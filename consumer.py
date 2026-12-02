import json
import os
import sys
import pika

from database import ImageAnalysisTask, SessionLocal, init_db
from detector import count_people_from_url

RABBITMQ_HOST = "localhost"
QUEUE_NAME = "image_analysis_queue"


def run_consumer(consumer_name: str):
    init_db()
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(host=RABBITMQ_HOST, heartbeat=600)
    )
    channel = connection.channel()
    channel.queue_declare(queue=QUEUE_NAME, durable=True)
    channel.basic_qos(prefetch_count=1)

    def callback(ch, method, properties, body):
        data = json.loads(body.decode("utf-8"))
        task_id = data["task_id"]
        image_url = data["url"]

        print(f"[{consumer_name}] Rozpoczynam analizę zadania {task_id}: {image_url}")
        db = SessionLocal()
        try:
            task = db.query(ImageAnalysisTask).filter(ImageAnalysisTask.id == task_id).first()
            if task:
                task.status = "in_progress"
                db.commit()

            people_count = count_people_from_url(image_url)

            if task:
                task.status = "done"
                task.people_count = people_count
                db.commit()

            print(f"[{consumer_name}] Zakończono {task_id} -> Wykryto osób: {people_count}")

        except Exception as e:
            print(f"[{consumer_name}] Błąd dla zadania {task_id}: {e}")
            task = db.query(ImageAnalysisTask).filter(ImageAnalysisTask.id == task_id).first()
            if task:
                task.status = "error"
                task.error_message = str(e)
                db.commit()
        finally:
            db.close()
            ch.basic_ack(delivery_tag=method.delivery_tag)

    channel.basic_consume(queue=QUEUE_NAME, on_message_callback=callback)
    print(f"[{consumer_name}] Oczekiwanie na obrazy do analizy (CTRL+C aby zakończyć)...")

    try:
        channel.start_consuming()
    except KeyboardInterrupt:
        print(f"\n[{consumer_name}] Zatrzymywanie...")
        channel.stop_consuming()
    finally:
        connection.close()


if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else f"Worker-{os.getpid()}"
    run_consumer(name)