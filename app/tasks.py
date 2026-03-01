import time
from .celery_app import celery
from .database import SessionLocal
from .models import Task

@celery.task
def execute_task(task_id: str):
    session = SessionLocal()
    task = session.get(Task, task_id)

    try:
        task.status = "running"
        session.commit()

        time.sleep(5)  # имитация выполнения

        task.status = "passed"
        task.result = "Test executed successfully"

    except Exception as e:
        task.status = "failed"
        task.result = str(e)

    finally:
        session.commit()
        session.close()