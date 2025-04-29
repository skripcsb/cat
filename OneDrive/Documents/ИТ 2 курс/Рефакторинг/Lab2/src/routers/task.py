from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from src.models import Task, User
from src.schemas import TaskCreate, TaskUpdate, TaskResponse
from src.db import get_db
from src.auth import get_current_user
import logging

logger = logging.getLogger(__name__)

def get_task_or_404(task_id: int, db: Session):
    task = db.query(Task).filter_by(id=task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

router = APIRouter(prefix="/tasks", tags=["tasks"])

@router.post("/", response_model=TaskResponse, status_code=201)
def create_task(
    task_data: TaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    logger.info("Creating a new task")
    user = db.query(User).options(joinedload(User.tasks)).filter_by(id=task_data.user_id).first() if task_data.user_id else None
    task = Task(**task_data.dict(), assigned_to=current_user)
    db.add(task)
    db.commit()
    db.refresh(task)
    logger.info(f"Task created with ID: {task.id}")
    return task

@router.get("/{task_id}", response_model=TaskResponse)
def get_task(task_id: int, db: Session = Depends(get_db)):
    return get_task_or_404(task_id, db)

@router.put("/{task_id}", response_model=TaskResponse)
def update_task(task_id: int, task_data: TaskUpdate, db: Session = Depends(get_db)):
    task = get_task_or_404(task_id, db)
    for key, value in task_data.dict(exclude_unset=True).items():
        setattr(task, key, value)
    db.commit()
    db.refresh(task)
    return task

@router.delete("/{task_id}", status_code=204)
def delete_task(task_id: int, db: Session = Depends(get_db)):
    task = get_task_or_404(task_id, db)
    db.delete(task)
    db.commit()