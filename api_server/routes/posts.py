from fastapi import APIRouter, HTTPException, UploadFile, File, Form

from api_server.schemas.post_schema import (
    PostCreate,
    PostUpdate,
    PostAudienceUpdate
)
from api_server.db_utils import fetch_one, fetch_all, execute_query

router = APIRouter()


POST_SELECT = """
    SELECT p.PostId,
           p.UserId,
           p.PostText,
           p.Audience,
           p.PostImage,
           p.Created_at,
           u.Fullname,
           u.Username,
           u.Photo
    FROM posts_tb p
    LEFT JOIN data_db u ON u.UserId = p.UserId
"""


@router.get("/")
def get_all_posts():
    posts = fetch_all(
        POST_SELECT + """
        WHERE COALESCE(p.Audience, 'Public') = 'Public'
        ORDER BY p.Created_at DESC
        LIMIT 30
        """
    )

    return {
        "success": True,
        "posts": posts
    }


@router.get("/user/{user_id}/all")
def get_user_posts(user_id: int):
    posts = fetch_all(
        POST_SELECT + """
        WHERE p.UserId = %s
        ORDER BY p.Created_at DESC
        """,
        (user_id,)
    )

    return {
        "success": True,
        "posts": posts
    }


@router.post("/with-image")
async def create_post_with_image(
    UserId: int = Form(...),
    PostText: str = Form(""),
    Audience: str = Form("Public"),
    image: UploadFile | None = File(None)
):
    image_bytes = None

    if image is not None:
        image_bytes = await image.read()

    result = execute_query(
        """
        INSERT INTO posts_tb
        (UserId, PostText, PostImage, Audience, Created_at)
        VALUES (%s, %s, %s, %s, NOW())
        """,
        (
            UserId,
            PostText,
            image_bytes,
            Audience
        )
    )

    if not result["success"]:
        raise HTTPException(
            status_code=400,
            detail=result["error"]
        )

    return {
        "success": True,
        "PostId": result["lastrowid"]
    }


@router.post("/")
def create_post(payload: PostCreate):
    result = execute_query(
        """
        INSERT INTO posts_tb
        (UserId, PostText, Audience, Created_at)
        VALUES (%s, %s, %s, NOW())
        """,
        (
            payload.UserId,
            payload.PostText,
            payload.Audience
        )
    )

    if not result["success"]:
        raise HTTPException(
            status_code=400,
            detail=result["error"]
        )

    return {
        "success": True,
        "PostId": result["lastrowid"]
    }


@router.get("/{post_id}")
def get_post(post_id: int):
    post = fetch_one(
        POST_SELECT + """
        WHERE p.PostId = %s
        LIMIT 1
        """,
        (post_id,)
    )

    if not post:
        raise HTTPException(
            status_code=404,
            detail="Post not found"
        )

    return post


@router.put("/{post_id}")
def update_post(post_id: int, payload: PostUpdate):
    result = execute_query(
        """
        UPDATE posts_tb
        SET PostText = %s
        WHERE PostId = %s
        LIMIT 1
        """,
        (
            payload.PostText,
            post_id
        )
    )

    return {
        "success": result["success"],
        "rowcount": result["rowcount"]
    }


@router.put("/{post_id}/audience")
def update_post_audience(post_id: int, payload: PostAudienceUpdate):
    result = execute_query(
        """
        UPDATE posts_tb
        SET Audience = %s
        WHERE PostId = %s
        LIMIT 1
        """,
        (
            payload.Audience,
            post_id
        )
    )

    return {
        "success": result["success"],
        "rowcount": result["rowcount"]
    }


@router.put("/{post_id}/image")
async def update_post_image(
    post_id: int,
    image: UploadFile = File(...)
):
    image_bytes = await image.read()

    result = execute_query(
        """
        UPDATE posts_tb
        SET PostImage = %s
        WHERE PostId = %s
        LIMIT 1
        """,
        (
            image_bytes,
            post_id
        )
    )

    return {
        "success": result["success"],
        "rowcount": result["rowcount"]
    }


@router.delete("/{post_id}/image")
def delete_post_image(post_id: int):
    result = execute_query(
        """
        UPDATE posts_tb
        SET PostImage = NULL
        WHERE PostId = %s
        LIMIT 1
        """,
        (post_id,)
    )

    return {
        "success": result["success"],
        "rowcount": result["rowcount"]
    }


@router.delete("/{post_id}")
def delete_post(post_id: int):
    result = execute_query(
        """
        DELETE FROM posts_tb
        WHERE PostId = %s
        LIMIT 1
        """,
        (post_id,)
    )

    return {
        "success": result["success"],
        "rowcount": result["rowcount"]
    }