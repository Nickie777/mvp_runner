from fastapi import FastAPI
from .database import Base, engine, SessionLocal
from .models import Scenario, Task
from .tasks import execute_task

app = FastAPI()

Base.metadata.create_all(bind=engine)


@app.post("/scenarios")
def create_scenario(name: str, code: str):
    session = SessionLocal()
    scenario = Scenario(name=name, code=code)
    session.add(scenario)
    session.commit()
    session.refresh(scenario)
    session.close()
    return {"id": str(scenario.id)}


@app.post("/run-test/{scenario_id}")
def run_test(scenario_id: str):
    session = SessionLocal()
    task = Task(scenario_id=scenario_id)
    session.add(task)
    session.commit()
    session.refresh(task)

    execute_task.delay(str(task.id))

    session.close()
    return {"task_id": str(task.id)}


@app.get("/tasks")
def list_tasks():
    session = SessionLocal()
    tasks = session.query(Task).all()
    result = [
        {"id": str(t.id), "status": t.status, "result": t.result}
        for t in tasks
    ]
    session.close()
    return result