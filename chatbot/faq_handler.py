# chatbot/faq_handler.py
"""
FAQ support for AI Fitness Buddy.

This lets the chatbot answer app-related questions using the same FAQ content
shown in the FitnessGo FAQ screen.
"""

import re
from typing import Optional


FAQS = [
    {
        "question": "What is FitnessGo?",
        "answer": "FitnessGo is a personalized fitness management app that helps you track calories, save favorite workouts and articles, set fitness goals, and improve your overall wellness.",
        "keywords": [
            "what is fitnessgo",
            "fitnessgo",
            "about fitnessgo",
            "fitness management app",
            "what does fitnessgo do",
        ],
    },
    {
        "question": "How does FitnessGo personalize my experience?",
        "answer": "FitnessGo uses your age, gender, height, weight, activity level, fitness goal, and health conditions to personalize calorie goals, workouts, and recommendations.",
        "keywords": [
            "personalize",
            "personalized",
            "how does fitnessgo personalize",
            "recommendations",
            "calorie goals",
            "fitness recommendation",
        ],
    },
    {
        "question": "How can an account be deactivated?",
        "answer": (
            "A FitnessGo account may be deactivated for two main reasons:\n\n"
            "1. The account has not been used for 1 year or more.\n"
            "2. The account has reached five (5) FitnessGo violations.\n\n"
            "Five violations can cause account deactivation."
        ),
        "keywords": [
            "admin deactivate account",
            "admin deactivate accounts",
            "deactivate account",
            "deactivated account",
            "account deactivated",
            "why account deactivated",
            "how admin deactivate accounts",
            "inactive account",
            "not used for 1 year",
            "not used for one year",
            "1 year inactive",
            "5 violations",
            "five violations",
            "fitnessgo violations",
            "violation account",
        ],
    },
    {
        "question": "How do I create a FitnessGo account?",
        "answer": (
            "[b]How to Create a FitnessGo Account[/b]\n\n"
            "1. Download the FitnessGo App.\n"
            "2. Tap [b]Sign Up[/b] or [b]Create Account[/b].\n"
            "3. Enter your username, email, and password.\n"
            "4. Enter your personal information.\n"
            "5. Verify your email using the 6-digit OTP.\n\n"
            "After verification, your FitnessGo account is ready to use."
        ),
        "keywords": [
            "create account",
            "create a new account",
            "new account",
            "make account",
            "make a new account",
            "sign up",
            "signup",
            "register",
            "registration",
            "otp",
            "verify email",
        ],
    },
    {
        "question": "How do I edit my profile information?",
        "answer": "Go to Profile > Edit Profile to update your personal information like name, age, gender, or weight.",
        "keywords": [
            "edit profile",
            "update profile",
            "change profile",
            "profile information",
            "update name",
            "update age",
            "update gender",
            "update weight",
        ],
    },
    {
        "question": "Can I update my fitness goals later?",
        "answer": "Yes. Go to Profile > My Goals > Edit Fitness Goals to update your goal, desired weight, and daily calorie target.",
        "keywords": [
            "update goal",
            "change goal",
            "fitness goal",
            "edit fitness goals",
            "desired weight",
            "daily calorie target",
        ],
    },
    {
        "question": "How do I change my profile picture?",
        "answer": "Go to Profile > Edit Profile Picture and upload a new photo.",
        "keywords": [
            "profile picture",
            "change photo",
            "edit photo",
            "upload photo",
            "change profile picture",
        ],
    },
    {
        "question": "How do I reset my password if I forget it?",
        "answer": "Click Forgot Password on the login screen, enter your email, verify the OTP, and create a new password.",
        "keywords": [
            "forgot password",
            "reset password",
            "forget password",
            "cannot login",
            "can't login",
            "otp password",
        ],
    },
    {
        "question": "How do I change my password while logged in?",
        "answer": "Go to Profile > Change Password, verify your email using OTP, then set a new password.",
        "keywords": [
            "change password",
            "new password",
            "password while logged in",
            "profile change password",
        ],
    },
    {
        "question": "Is my personal data secure?",
        "answer": "Yes. FitnessGo securely stores your data and protects your account using email verification and password security.",
        "keywords": [
            "data secure",
            "secure",
            "security",
            "personal data",
            "privacy",
            "account security",
            "is my data safe",
        ],
    },
    {
        "question": "How do I log my food intake?",
        "answer": "Go to Calorie Counter, enter food type, weight, meal type (breakfast, lunch, snack, dinner), and save it.",
        "keywords": [
            "log food",
            "food intake",
            "add food",
            "calorie counter",
            "track food",
            "meal type",
            "breakfast",
            "lunch",
            "snack",
            "dinner",
        ],
    },
    {
        "question": "Does FitnessGo calculate calories automatically?",
        "answer": "Yes. The Calorie Counter helps estimate food calories based on your input.",
        "keywords": [
            "calculate calories automatically",
            "food calories",
            "estimate calories",
            "automatic calories",
            "calorie estimate",
        ],
    },
    {
        "question": "Can I edit or delete food entries?",
        "answer": "Yes. Go to Activity Log > Food, select an entry, and edit or delete it.",
        "keywords": [
            "edit food",
            "delete food",
            "food entries",
            "remove food",
            "activity log food",
        ],
    },
    {
        "question": "Can I view my past calorie intake?",
        "answer": "Yes. Use the calendar view in the Activity Log to see food entries by date.",
        "keywords": [
            "past calorie",
            "calorie history",
            "view old food",
            "activity log",
            "calendar",
            "food entries by date",
        ],
    },
    {
        "question": "Does FitnessGo provide workout exercises?",
        "answer": "Yes. FitnessGo provides beginner, intermediate, and advanced workout routines.",
        "keywords": [
            "workout exercises",
            "provide workout",
            "exercise routines",
            "beginner workout",
            "intermediate workout",
            "advanced workout",
        ],
    },
    {
        "question": "Can I save workouts or exercises?",
        "answer": "Yes. You can save exercises and view them later in Activity Log > Workouts.",
        "keywords": [
            "save workout",
            "save exercise",
            "saved exercises",
            "saved workouts",
            "activity log workouts",
        ],
    },
    {
        "question": "What is the Wellness Hub?",
        "answer": "The Wellness Hub provides health articles, exercise guides, and fitness tips to support your wellness journey.",
        "keywords": [
            "wellness hub",
            "health articles",
            "exercise guides",
            "fitness tips",
            "wellness articles",
        ],
    },
    {
        "question": "Can I save health articles?",
        "answer": "Yes. Saved articles are available in Activity Log > Articles.",
        "keywords": [
            "save article",
            "save health articles",
            "saved articles",
            "activity log articles",
        ],
    },
    {
        "question": "What is the Fitness Wall?",
        "answer": "The Fitness Wall is a feature in FitnessGo where users can post fitness-related content such as workouts, progress updates, and motivational messages. It serves as a space to share personal fitness journeys and view posts from other users.",
        "keywords": [
            "what is fitness wall",
            "what is the fitness wall",
            "fitness wall feature",
            "fitness wall meaning",
            "fitness feed",
        ],
    },
    {
        "question": "Who can see my posts on the Fitness Wall?",
        "answer": "Public posts are visible to all FitnessGo users. Private posts are visible only to the post owner. However, all posts, public and private, may be reviewed by authorized system administrators for moderation and system management purposes only.",
        "keywords": [
            "who can see my posts",
            "post privacy",
            "public post",
            "private post",
            "see my posts",
            "visible posts",
            "who can view my post",
        ],
    },
    {
        "question": "What type of content can I post on the Fitness Wall?",
        "answer": "You can post:\n\n• Workout routines\n• Fitness progress updates\n• Motivational or wellness messages\n• Fitness-related photos\n\nContent should be respectful and appropriate.",
        "keywords": [
            "what can i post",
            "allowed post",
            "allowed content",
            "content can i post",
            "fitness wall content",
            "workout routine post",
            "fitness photo",
        ],
    },
    {
        "question": "What type of posts are not allowed?",
        "answer": "Not allowed posts include:\n\n• Offensive, explicit, or hateful content\n• Harassment or bullying\n• Misleading or harmful fitness information\n• Spam or non-fitness-related content",
        "keywords": [
            "not allowed",
            "inappropriate post",
            "violations",
            "offensive",
            "explicit",
            "hateful",
            "harassment",
            "bullying",
            "misleading",
            "harmful fitness information",
            "spam",
            "non fitness",
        ],
    },
    {
        "question": "What happens if I post inappropriate content?",
        "answer": "If a post violates system rules, the following actions may be taken:\n\n• Post removal\n• Warning notification\n• Account deactivation for repeated or serious violations",
        "keywords": [
            "inappropriate content",
            "post removed",
            "warning",
            "warning notification",
            "account deactivation",
            "violation",
            "violates rules",
            "serious violation",
        ],
    },
    {
        "question": "Can I edit or delete my posts?",
        "answer": "Yes. Tap the three dots on your post to edit, change privacy, or delete it. You can edit or delete your own Fitness Wall posts at any time. Other users cannot modify your posts.",
        "keywords": [
            "edit post",
            "delete post",
            "remove post",
            "change privacy",
            "three dots",
            "modify my post",
            "can i edit my posts",
            "can i delete my posts",
        ],
    },
    {
        "question": "Why was my post removed from the Fitness Wall?",
        "answer": "Your post may have been removed by an administrator because it contained inappropriate or offensive content, violated FitnessGo’s community guidelines, or included misleading or harmful information. Repeated violations may result in account restrictions.",
        "keywords": [
            "why was my post removed",
            "who deleted my post",
            "who removed my post",
            "deleted my post",
            "removed my post",
            "admin deleted my post",
            "admin removed my post",
            "administrator deleted my post",
            "administrator removed my post",
            "post deleted",
            "post removed",
            "removed from fitness wall",
            "deleted from fitness wall",
            "community guidelines",
            "account restrictions",
            "harmful information",
            "misleading information",
        ],
    },
    {
        "question": "Why can’t I see some posts on the Fitness Wall?",
        "answer": "You may not see certain posts if:\n\n• The post is set to Private\n• The post was removed by an administrator\n• The account that created the post has been deactivated",
        "keywords": [
            "cant see posts",
            "can't see posts",
            "cannot see posts",
            "missing posts",
            "some posts not showing",
            "private post",
            "post not visible",
            "account deactivated",
        ],
    },
    {
        "question": "Is the Fitness Wall available to all users?",
        "answer": "Yes. All active FitnessGo users can access the Fitness Wall and create posts.",
        "keywords": [
            "fitness wall available",
            "all users",
            "active users",
            "access fitness wall",
            "create posts",
        ],
    },
    {
        "question": "How does the Fitness Wall help users stay motivated?",
        "answer": "By viewing fitness updates and progress from other users, the Fitness Wall encourages consistency, inspiration, and awareness of healthy lifestyles—even without direct interaction features.",
        "keywords": [
            "stay motivated",
            "motivation",
            "fitness wall help",
            "fitness updates",
            "progress from other users",
            "healthy lifestyle",
            "inspiration",
        ],
    },
    {
        "question": "Are Fitness Wall activities monitored?",
        "answer": "Yes. All Fitness Wall posts, including private posts, may be reviewed by administrators. Moderation activities are logged for accountability.",
        "keywords": [
            "activities monitored",
            "fitness wall monitored",
            "posts monitored",
            "private posts reviewed",
            "moderation logged",
            "accountability",
        ],
    },
    {
        "question": "Why is moderation necessary?",
        "answer": "Moderation helps maintain a safe, respectful, and fitness-focused environment for all users.",
        "keywords": [
            "why moderation",
            "moderation necessary",
            "safe environment",
            "respectful environment",
            "fitness focused",
            "community safety",
        ],
    },
    {
        "question": "Is my information protected?",
        "answer": "Yes. Admin access is limited to authorized personnel and is used strictly for moderation and system management purposes.",
        "keywords": [
            "information protected",
            "admin access",
            "authorized personnel",
            "system management",
            "moderation purposes",
            "privacy protected",
        ],
    },
    {
        "question": "Can I set my post privacy?",
        "answer": "Yes. You can choose whether your post is public or private.",
        "keywords": [
            "set post privacy",
            "post privacy",
            "public or private",
            "make post private",
            "make post public",
            "privacy setting",
        ],
    },
    {
        "question": "What is the AI Fitness Buddy?",
        "answer": "The AI Fitness Buddy helps answer questions about workouts, calorie tracking, wellness articles, and app navigation.",
        "keywords": [
            "ai fitness buddy",
            "fitness buddy",
            "chatbot",
            "ai chatbot",
            "app navigation",
            "ask questions",
        ],
    },
    {
        "question": "Can I use FitnessGo offline?",
        "answer": "No. FitnessGo requires an active internet connection to access features such as calorie tracking, workout content, wellness articles, and data synchronization.",
        "keywords": [
            "offline",
            "without internet",
            "internet connection",
            "use offline",
            "data synchronization",
            "no internet",
        ],
    },
    {
        "question": "Who can manage or moderate Fitness Wall content?",
        "answer": "System administrators can review and manage Fitness Wall posts to ensure all content follows community guidelines.",
        "keywords": [
            "who can manage fitness wall",
            "who can moderate",
            "moderate fitness wall",
            "manage fitness wall",
            "system administrators",
            "community guidelines",
        ],
    },
    {
        "question": "What can administrators see on the Fitness Wall?",
        "answer": "Administrators can view:\n\n• All posts (public and private)\n• Post content (text and images)\n• Post creation date and time\n• Post visibility setting",
        "keywords": [
            "what can administrators see",
            "what can admins see",
            "admin see posts",
            "administrator view",
            "public and private posts",
            "post content",
            "post visibility",
            "creation date",
        ],
    },
    {
        "question": "Can administrators edit user posts?",
        "answer": "No. Administrators cannot edit user posts. They can only delete or remove posts that violate FitnessGo’s community guidelines.",
        "keywords": [
            "can administrators edit user posts",
            "can administrators edit",
            "can administrator edit",
            "can admins edit",
            "can admin edit",
            "can the admin edit",
            "admin edit my post",
            "admin edit my posts",
            "admin edit user post",
            "admin edit user posts",
            "administrator edit user posts",
            "administrator edit my posts",
        ],
    },
    {
        "question": "Can Fitness Wall activity affect my account status?",
        "answer": "Yes. Accounts that accumulate five (5) violations related to Fitness Wall posts will be automatically deactivated by the system.",
        "keywords": [
            "account status",
            "five violations",
            "5 violations",
            "automatically deactivated",
            "account deactivated",
            "fitness wall violations",
            "affect my account",
        ],
    },
]


def _normalize(text: str) -> str:
    """Normalize text for easier matching."""
    text = text.lower()
    text = text.replace("’", "'")
    text = re.sub(r"[^a-z0-9\s']", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def _tokens(text: str) -> set:
    """Convert text into searchable tokens."""
    return set(re.findall(r"\b[a-z0-9]+\b", _normalize(text)))


# ================================
# CONTEXT-BASED FAQ UNDERSTANDING
# ================================

STOPWORDS = {
    "i", "me", "my", "mine", "you", "your", "the", "a", "an",
    "is", "are", "was", "were", "do", "does", "did", "can",
    "could", "would", "should", "to", "in", "on", "of", "for",
    "and", "or", "it", "this", "that", "with", "at", "by"
}

CONTEXT_WORDS = {
    "admin": {
        "admin", "admins", "administrator", "administrators",
        "moderator", "moderators", "system"
    },
    "user": {
        "i", "me", "my", "mine", "user", "users", "owner"
    },
    "post": {
        "post", "posts", "content", "photo", "photos",
        "message", "messages", "update", "updates"
    },
    "edit": {
        "edit", "edited", "editing", "modify", "modified", "modifying",
        "change", "changed", "changing", "update", "updated", "updating",
        "alter", "altered", "revise", "revised"
    },
    "delete": {
        "delete", "deleted", "deleting", "remove", "removed", "removing",
        "erase", "erased", "erasing"
    },
    "view": {
        "see", "view", "read", "access", "check", "review", "look"
    },
    "privacy": {
        "privacy", "private", "public", "visible", "visibility"
    },
    "moderation": {
        "moderate", "moderation", "manage", "review", "monitor",
        "monitored", "guidelines", "rules"
    },
    "violation": {
        "violation", "violations", "inappropriate", "offensive",
        "explicit", "hateful", "harassment", "bullying", "misleading",
        "harmful", "spam", "deactivate", "deactivated", "warning"
    },
}


FAQ_CONTEXT_ANSWERS = {
    "admin_edit_post": (
        "No. Administrators cannot edit user posts. "
        "They can only delete or remove posts that violate FitnessGo’s community guidelines."
    ),

    "admin_delete_post": (
        "Yes. Administrators can delete or remove posts that violate "
        "FitnessGo’s community guidelines, but they cannot edit user posts."
    ),

    "admin_view_post": (
        "Yes. Administrators can see public and private Fitness Wall posts "
        "for moderation and system management purposes only."
    ),

    "user_manage_post": (
        "Yes. Tap the three dots on your post to edit, change privacy, or delete it."
    ),

    "post_removed": (
        "Your post may have been removed by an administrator because it contained "
        "inappropriate or offensive content, violated FitnessGo’s community guidelines, "
        "or included misleading or harmful information. Repeated violations may result "
        "in account restrictions."
    ),

    "cannot_see_posts": (
        "You may not see certain posts if the post is set to Private, "
        "the post was removed by an administrator, or the account that created "
        "the post has been deactivated."
    ),

    "post_visibility": (
        "Public posts are visible to all FitnessGo users. Private posts are visible "
        "only to the post owner. However, all posts, public and private, may be reviewed "
        "by authorized system administrators for moderation and system management purposes only."
    ),

    "allowed_posts": (
        "You can post workout routines, fitness progress updates, motivational or wellness "
        "messages, and fitness-related photos. Content should be respectful and appropriate."
    ),

    "not_allowed_posts": (
        "Not allowed posts include offensive, explicit, or hateful content, harassment "
        "or bullying, misleading or harmful fitness information, spam, or non-fitness-related content."
    ),

    "moderation": (
        "Moderation helps maintain a safe, respectful, and fitness-focused environment "
        "for all users. All Fitness Wall posts, including private posts, may be reviewed "
        "by administrators, and moderation activities are logged for accountability."
    ),

    "account_status": (
        "Yes. Accounts that accumulate five (5) violations related to Fitness Wall posts "
        "will be automatically deactivated by the system."
    ),

    "fitness_wall_definition": (
        "The Fitness Wall is a feature in FitnessGo where users can post fitness-related "
        "content such as workouts, progress updates, and motivational messages. It serves "
        "as a space to share personal fitness journeys and view posts from other users."
    ),
}


def _clean_tokens(text: str) -> set:
    """Remove common words so matching becomes cleaner."""
    return _tokens(text) - STOPWORDS


def _has_any(tokens: set, group_name: str) -> bool:
    """Check if message tokens contain any word from a context group."""
    return bool(tokens & CONTEXT_WORDS[group_name])


def _has_phrase(text: str, phrases: list[str]) -> bool:
    """Check if normalized text contains any phrase."""
    return any(_normalize(phrase) in text for phrase in phrases)


def _get_message_context(message: str) -> dict:
    """
    Convert user message into context flags.

    Example:
    'Can the admin see my private post?'
    actor_admin = True
    target_post = True
    action_view = True
    has_privacy = True
    """
    text = _normalize(message)
    tokens = _tokens(text)

    target_fitness_wall = _has_phrase(text, [
        "fitness wall",
        "wall post",
        "wall posts",
        "fitness wall post",
        "fitness wall posts",
    ])

    target_post = (
        target_fitness_wall
        or _has_any(tokens, "post")
        or _has_phrase(text, ["my post", "user post", "user posts"])
    )

    action_edit = (
        _has_any(tokens, "edit")
        or _has_phrase(text, [
            "change my post",
            "change post",
            "change privacy",
            "change visibility",
        ])
    )

    action_delete = (
        _has_any(tokens, "delete")
        or _has_phrase(text, [
            "taken down",
            "take down",
            "post gone",
            "post disappeared",
            "my post disappeared",
            "my post is gone",
            "my post was gone",
            "missing post",
            "post missing",
            "not showing",
        ])
    )

    action_view = (
        _has_any(tokens, "view")
        or _has_phrase(text, [
            "can look at",
            "can access",
            "can check",
            "can review",
            "can't see",
            "cant see",
            "cannot see",
            "not see",
        ])
    )

    return {
        "text": text,
        "tokens": tokens,

        "actor_admin": _has_any(tokens, "admin"),
        "actor_user": _has_any(tokens, "user"),

        "target_post": target_post,
        "target_fitness_wall": target_fitness_wall,

        "action_edit": action_edit,
        "action_delete": action_delete,
        "action_view": action_view,

        "has_privacy": _has_any(tokens, "privacy"),
        "has_moderation": _has_any(tokens, "moderation"),
        "has_violation": _has_any(tokens, "violation"),

        "asks_who": "who" in tokens,
        "asks_why": "why" in tokens,
        "asks_how": "how" in tokens,
        "asks_can": "can" in tokens,
    }


def _understand_faq_context(message: str) -> Optional[str]:
    """
    Understand FAQ context based on:
    - actor: admin or user
    - action: edit, delete, view, moderate
    - target: post or Fitness Wall
    """
    ctx = _get_message_context(message)
    text = ctx["text"]

    if not text:
        return None

    # ============================================================
    # 1. ADMIN QUESTIONS MUST COME FIRST
    # ============================================================

    if ctx["target_post"] and ctx["actor_admin"] and ctx["action_edit"]:
        return FAQ_CONTEXT_ANSWERS["admin_edit_post"]

    if ctx["target_post"] and ctx["actor_admin"] and ctx["action_delete"]:
        return FAQ_CONTEXT_ANSWERS["admin_delete_post"]

    if ctx["target_post"] and ctx["actor_admin"] and (ctx["action_view"] or ctx["has_privacy"]):
        return FAQ_CONTEXT_ANSWERS["admin_view_post"]

    # ============================================================
    # 2. VISIBILITY / PRIVACY QUESTIONS
    # ============================================================

    if ctx["target_post"] and (
        ctx["has_privacy"]
        or ctx["action_view"]
        or _has_phrase(text, [
            "who can see my post",
            "who can see my private post",
            "who can view my post",
            "who can view my private post",
            "who sees my post",
            "who sees my private post",
            "can people see my private post",
            "can others see my private post",
        ])
    ):
        return FAQ_CONTEXT_ANSWERS["post_visibility"]

    # ============================================================
    # 3. USER CANNOT SEE POSTS
    # ============================================================

    if ctx["target_post"] and _has_phrase(text, [
        "can't see",
        "cant see",
        "cannot see",
        "not see",
        "some posts",
        "missing posts",
        "posts missing",
        "post not visible",
        "not showing",
    ]):
        return FAQ_CONTEXT_ANSWERS["cannot_see_posts"]

    # ============================================================
    # 4. REMOVED / DELETED POSTS
    # ============================================================

    if ctx["target_post"] and (
        ctx["action_delete"]
        or _has_phrase(text, [
            "who deleted my post",
            "who removed my post",
            "why was my post removed",
            "why was my post deleted",
            "my post disappeared",
            "my post is gone",
            "my post was removed",
            "my post was deleted",
            "post deleted",
            "post removed",
        ])
    ):
        return FAQ_CONTEXT_ANSWERS["post_removed"]

    # ============================================================
    # 5. USER OWN POST CONTROLS
    # ============================================================

    if (
        ctx["target_post"]
        and ctx["actor_user"]
        and not ctx["actor_admin"]
        and (ctx["action_edit"] or ctx["action_delete"] or ctx["has_privacy"])
        and not ctx["action_view"]
        and not ctx["asks_who"]
        and not ctx["asks_why"]
    ):
        return FAQ_CONTEXT_ANSWERS["user_manage_post"]

    # ============================================================
    # 6. FITNESS WALL CONTENT RULES
    # ============================================================

    if ctx["target_fitness_wall"] and _has_phrase(text, [
        "what can i post",
        "what content can i post",
        "allowed content",
        "allowed post",
        "what type of content",
    ]):
        return FAQ_CONTEXT_ANSWERS["allowed_posts"]

    if ctx["target_post"] and (
        ctx["has_violation"]
        or _has_phrase(text, [
            "not allowed",
            "not permitted",
            "against the rules",
            "violates rules",
            "community guidelines",
        ])
    ):
        return FAQ_CONTEXT_ANSWERS["not_allowed_posts"]

    # ============================================================
    # 7. MODERATION / MONITORING
    # ============================================================

    if ctx["target_fitness_wall"] and (
        ctx["has_moderation"]
        or _has_phrase(text, [
            "why moderation",
            "why is moderation needed",
            "why is moderation necessary",
            "are posts monitored",
            "fitness wall monitored",
        ])
    ):
        return FAQ_CONTEXT_ANSWERS["moderation"]

    # ============================================================
    # 8. ACCOUNT STATUS
    # ============================================================

    if _has_phrase(text, [
        "affect my account",
        "account status",
        "five violations",
        "5 violations",
        "account deactivated",
        "automatically deactivated",
    ]):
        return FAQ_CONTEXT_ANSWERS["account_status"]

    # ============================================================
    # 9. FITNESS WALL DEFINITION
    # ============================================================

    if ctx["target_fitness_wall"] and _has_phrase(text, [
        "what is",
        "what's",
        "meaning",
        "explain",
    ]):
        return FAQ_CONTEXT_ANSWERS["fitness_wall_definition"]

    return None


def detect_faq_context(message: str) -> bool:
    """
    Used by intent_detector.py.
    Returns True if the message is an FAQ-style app question.
    """
    return _understand_faq_context(message) is not None


def answer_faq_question(message: str) -> Optional[str]:
    """
    Return the best FAQ answer.
    Priority:
    1. Context-based understanding
    2. FAQ fallback scoring
    """
    text = _normalize(message)

    if not text:
        return None

    # 1. Context-based answer
    context_answer = _understand_faq_context(message)
    if context_answer:
        return context_answer

    # 2. Fallback FAQ scoring
    best_faq = None
    best_score = 0
    msg_tokens = _clean_tokens(text)

    for faq in FAQS:
        score = 0

        question = _normalize(faq["question"])
        question_tokens = _clean_tokens(question)

        if question in text:
            score += 25

        keyword_tokens = set()

        for keyword in faq["keywords"]:
            kw = _normalize(keyword)
            keyword_tokens |= _clean_tokens(kw)

            if kw and kw in text:
                score += 8 + len(kw.split())

        score += len(msg_tokens & question_tokens) * 2
        score += len(msg_tokens & keyword_tokens)

        if score > best_score:
            best_score = score
            best_faq = faq

    if best_faq and best_score >= 4:
        return best_faq["answer"]

    return None