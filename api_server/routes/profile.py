import base64

from fastapi import APIRouter, HTTPException

from my_connector import auth_tbl
from api_server.schemas.profile_schema import (
    ProfileUpdate,
    ProfilePhotoUpdate,
    GoalUpdate,
    DailyGoalRequest
)
from api_server.db_utils import fetch_one, execute_query

router = APIRouter()


def decode_base64_image(photo_base64: str):
    if not photo_base64:
        return None

    if photo_base64.startswith("data:image") and "," in photo_base64:
        photo_base64 = photo_base64.split(",", 1)[1]

    return base64.b64decode(photo_base64)


@router.get("/{user_id}")
def get_profile(user_id: int):
    profile = fetch_one(
        """
        SELECT UserId, Username, Email, Fullname, Age, Gender,
               Height, Weight, ActivityLevel, Goal, DesiredWeight,
               HasHealthConditions, WhatHealthConditions, Photo, BMI,
               DailyNetGoal, BMIStatus, LastLogin, AccountStatus,
               ViolationCount, DeactivationReason, Created_at, Updated_at
        FROM data_db
        WHERE UserId = %s
        LIMIT 1
        """,
        (user_id,)
    )

    if not profile:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return profile


@router.put("/{user_id}")
def update_profile(user_id: int, payload: ProfileUpdate):
    updated = auth_tbl.update_user_profile(
        user_id=user_id,
        username=payload.Username,
        fullname=payload.Fullname,
        age=payload.Age,
        gender=payload.Gender,
        height=payload.Height,
        weight=payload.Weight,
        activity=payload.ActivityLevel,
        has_condition=payload.HasHealthConditions,
        condition=payload.WhatHealthConditions
    )

    return {
        "success": updated
    }


@router.put("/{user_id}/photo")
def update_profile_photo(user_id: int, payload: ProfilePhotoUpdate):
    try:
        photo_bytes = decode_base64_image(payload.Photo)

        result = execute_query(
            """
            UPDATE data_db
            SET Photo = %s,
                Updated_at = NOW()
            WHERE UserId = %s
            LIMIT 1
            """,
            (photo_bytes, user_id)
        )

        return {
            "success": result["success"],
            "rowcount": result["rowcount"]
        }

    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid photo data: {str(e)}"
        )


@router.put("/{user_id}/goals")
def update_goals(user_id: int, payload: GoalUpdate):
    result = execute_query(
        """
        UPDATE data_db
        SET Goal = %s,
            DesiredWeight = %s,
            DailyNetGoal = %s,
            Updated_at = NOW()
        WHERE UserId = %s
        LIMIT 1
        """,
        (
            payload.Goal,
            payload.DesiredWeight,
            payload.DailyNetGoal,
            user_id
        )
    )

    return {
        "success": result["success"],
        "rowcount": result["rowcount"]
    }


@router.post("/calculate-daily-goal")
def calculate_daily_goal(payload: DailyGoalRequest):
    try:
        daily_goal = auth_tbl.calculate_daily_goal(
            weight=payload.Weight,
            height=payload.Height,
            age=payload.Age,
            gender=payload.Gender,
            activity=payload.ActivityLevel,
            goal=payload.Goal,
            desired_weight=payload.DesiredWeight,
            health_condition=payload.WhatHealthConditions
        )

        return {
            "success": True,
            "DailyNetGoal": daily_goal
        }

    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )