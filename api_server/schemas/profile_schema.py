from pydantic import BaseModel
from typing import Optional


class ProfileUpdate(BaseModel):
    Username: str
    Fullname: str
    Age: int
    Gender: str
    Height: float
    Weight: float
    ActivityLevel: str
    HasHealthConditions: str
    WhatHealthConditions: Optional[str] = None


class ProfilePhotoUpdate(BaseModel):
    Photo: str


class GoalUpdate(BaseModel):
    Goal: str
    DesiredWeight: Optional[float] = None
    DailyNetGoal: Optional[float] = None


class DailyGoalRequest(BaseModel):
    Weight: float
    Height: float
    Age: int
    Gender: str
    ActivityLevel: str
    Goal: str
    DesiredWeight: Optional[float] = None
    WhatHealthConditions: Optional[str] = None