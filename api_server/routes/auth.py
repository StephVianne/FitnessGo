from fastapi import APIRouter, HTTPException, Query

from my_connector import auth_tbl
from api_server.schemas.auth_schema import (
    LoginRequest,
    RegisterRequest,
    VerifyPasswordRequest,
    PasswordChangeRequest
)
from api_server.db_utils import fetch_one, execute_query

router = APIRouter()


@router.get("/test-db")
def test_db():
    return {
        "connected": auth_tbl.db is not None
    }


@router.post("/login")
def login(payload: LoginRequest):
    user_id = auth_tbl.check_password(
        payload.username,
        payload.password
    )

    if not user_id:
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    user = fetch_one(
        """
        SELECT UserId, Fullname, AccountStatus, DeactivationReason
        FROM data_db
        WHERE UserId = %s
        LIMIT 1
        """,
        (user_id,)
    )

    account_status = str(user.get("AccountStatus") or "").strip().lower() if user else ""
    is_deactivated = account_status == "deactivated"

    if is_deactivated:
        return {
            "success": False,
            "UserId": user_id,
            "fullname": user.get("Fullname") if user else None,
            "account_status": "deactivated",
            "reason": user.get("DeactivationReason") if user else None,
            "message": "Account is deactivated"
        }

    execute_query(
        """
        UPDATE data_db
        SET LastLogin = NOW()
        WHERE UserId = %s
        LIMIT 1
        """,
        (user_id,)
    )

    return {
        "success": True,
        "UserId": user_id,
        "fullname": user.get("Fullname") if user else None,
        "account_status": "active",
        "message": "Login successful"
    }


@router.post("/register")
def register(payload: RegisterRequest):
    if auth_tbl.username_exists(payload.Username):
        raise HTTPException(
            status_code=400,
            detail="Username already exists"
        )

    if auth_tbl.email_exists(payload.Email):
        raise HTTPException(
            status_code=400,
            detail="Email already exists"
        )

    try:
        user_id, bmi, bmi_status, daily_goal = auth_tbl.insert_info(
            username=payload.Username,
            email=payload.Email,
            password=payload.Password,
            fullname=payload.Fullname,
            age=payload.Age,
            gender=payload.Gender,
            height=payload.Height,
            weight=payload.Weight,
            goal=payload.Goal,
            activity=payload.ActivityLevel,
            desired_weight=payload.DesiredWeight,
            has_health_condition=payload.HasHealthConditions,
            specific_condition=payload.WhatHealthConditions
        )

        return {
            "success": True,
            "UserId": user_id,
            "BMI": bmi,
            "BMIStatus": bmi_status,
            "DailyNetGoal": daily_goal,
            "message": "Registration successful"
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


@router.put("/last-login/{user_id}")
def update_last_login(user_id: int):
    result = execute_query(
        """
        UPDATE data_db
        SET LastLogin = NOW()
        WHERE UserId = %s
        LIMIT 1
        """,
        (user_id,)
    )

    return {
        "success": result["success"],
        "rowcount": result["rowcount"]
    }


@router.get("/status/{user_id}")
def get_account_status(user_id: int):
    row = fetch_one(
        """
        SELECT UserId, AccountStatus, DeactivationReason
        FROM data_db
        WHERE UserId = %s
        LIMIT 1
        """,
        (user_id,)
    )

    if not row:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    account_status = str(row.get("AccountStatus") or "").strip().lower()
    is_deactivated = account_status == "deactivated"

    return {
        "success": True,
        "UserId": user_id,
        "account_status": "deactivated" if is_deactivated else "active",
        "is_deactivated": is_deactivated,
        "reason": row.get("DeactivationReason")
    }


@router.get("/user-id-by-email")
def get_user_id_by_email(email: str = Query(...)):
    row = fetch_one(
        """
        SELECT UserId
        FROM data_db
        WHERE Email = %s
        LIMIT 1
        """,
        (email,)
    )

    if not row:
        return {
            "success": False,
            "UserId": None,
            "message": "Email not registered"
        }

    return {
        "success": True,
        "UserId": row["UserId"]
    }


@router.get("/username-exists")
def username_exists(username: str = Query(...)):
    return {
        "success": True,
        "exists": auth_tbl.username_exists(username)
    }


@router.get("/email-exists")
def email_exists(email: str = Query(...)):
    return {
        "success": True,
        "exists": auth_tbl.email_exists(email)
    }


@router.post("/verify-password")
def verify_password(payload: VerifyPasswordRequest):
    valid = auth_tbl.verify_user_password(
        payload.UserId,
        payload.Password
    )

    return {
        "success": True,
        "valid": valid
    }


@router.put("/password/{user_id}")
def update_password(user_id: int, payload: PasswordChangeRequest):
    updated = auth_tbl.update_password(
        user_id,
        payload.Password
    )

    return {
        "success": updated
    }


@router.get("/login-notice/{user_id}")
def get_login_notice(user_id: int):
    row = fetch_one(
        """
        SELECT LoginNotice, ShowLoginNotice
        FROM data_db
        WHERE UserId = %s
        LIMIT 1
        """,
        (user_id,)
    )

    if not row:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return {
        "success": True,
        "LoginNotice": row.get("LoginNotice"),
        "ShowLoginNotice": row.get("ShowLoginNotice") or 0
    }


@router.put("/login-notice/{user_id}/clear")
def clear_login_notice(user_id: int):
    result = execute_query(
        """
        UPDATE data_db
        SET ShowLoginNotice = 0
        WHERE UserId = %s
        LIMIT 1
        """,
        (user_id,)
    )

    return {
        "success": result["success"],
        "rowcount": result["rowcount"]
    }