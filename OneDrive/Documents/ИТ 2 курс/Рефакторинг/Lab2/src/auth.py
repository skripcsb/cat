from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session
from src.db import get_db
from src.models import User

def get_current_user(db: Session = Depends(get_db)):
    user = db.query(User).filter_by(id=1).first()  
    if not user:
        raise HTTPException(status_code=401, detail="User not authenticated")
    return user