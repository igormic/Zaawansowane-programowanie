import json
import uuid
import pika
from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from database import ImageAnalysisTask, get_db, init_db
from detector import count_people_from_url

init_db()

app = FastAPI(title="People Detection API + RabbitMQ")

RABBITMQ_HOST = "localhost"
QUEUE_NAME = "image_analysis_queue"


class ImageRequest(BaseModel):
    url: str


def publish_to_rabbitmq(payload: dict) -> None:
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(host=RABBITMQ_HOST)
    )
    channel = connection.channel()
    channel.queue_declare(queue=QUEUE_NAME, durable=True)
    channel.basic_publish(
        exchange="",
        routing_key=QUEUE_NAME,
        body=json.dumps(payload),
        properties=pika.BasicProperties(delivery_mode=pika.DeliveryMode.Persistent),
    )
    connection.close()


@app.post("/analyze_img_sync")
def analyze_image_sync(request: ImageRequest):
    try:
        count = count_people_from_url(request.url)
        return {"url": request.url, "people_count": count}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/analyze_img")
def analyze_image_async(request: ImageRequest, db: Session = Depends(get_db)):
    task_id = str(uuid.uuid4())[:8]

    new_task = ImageAnalysisTask(
        id=task_id,
        image_url=request.url,
        status="pending",
    )
    db.add(new_task)
    db.commit()

    publish_to_rabbitmq({"task_id": task_id, "url": request.url})

    return {
        "message": "Zdjęcie przekazane do analizy w tle",
        "task_id": task_id,
        "status": "pending",
        "result_url": f"/results/{task_id}",
    }


@app.get("/results/{task_id}")
def get_analysis_result(task_id: str, db: Session = Depends(get_db)):
    task = db.query(ImageAnalysisTask).filter(ImageAnalysisTask.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Nie znaleziono zadania")

    return {
        "task_id": task.id,
        "url": task.image_url,
        "status": task.status,
        "people_count": task.people_count,
        "error": task.error_message,
    }