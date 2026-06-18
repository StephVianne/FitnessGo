# intent_detector.py

from chatbot.faq_handler import detect_faq_context
import re
from chatbot.intents import INTENTS
from chatbot.data_extractors import (
    extract_height_weight,
    extract_activity_level
)
from chatbot.workout_handler import (
    extract_goal_from_text,
    extract_level_from_text
)


# =========================
# SAFE KEYWORD MATCHER
# =========================
def contains_phrase(message: str, phrases: list) -> bool:
    """
    Safely checks if a keyword or phrase exists in the message.

    - Single words must match as whole words only.
    - Multi-word phrases can match normally.
    """
    for phrase in phrases:
        phrase = phrase.lower().strip()

        if " " in phrase:
            if phrase in message:
                return True
        else:
            if re.search(rf"\b{re.escape(phrase)}\b", message):
                return True

    return False


def is_greeting_only(message: str, words: list) -> bool:
    greeting_words = [
        "hi", "hey", "hello", "yo", "sup", "hiya", "kamusta"
    ]

    if len(words) <= 3 and any(word in words for word in greeting_words):
        return True

    if message in [
        "good morning",
        "good afternoon",
        "good evening",
        "what's up",
        "whats up"
    ]:
        return True

    return False


def has_height_weight_context(message: str) -> bool:
    height_weight_keywords = [
        "cm", "centimeter", "centimeters",
        "kg", "kilogram", "kilograms",
        "lbs", "lb", "pounds", "pound",
        "height", "weight", "weigh",
        "feet", "foot", "ft", "inch", "inches",
        "tall"
    ]

    return contains_phrase(message, height_weight_keywords) or "'" in message


def is_age_only_message(message: str) -> bool:
    age_patterns = [
        r"\b\d+\s*(yrs?|years?)\s*old\b",
        r"\bage\s*[:\-]?\s*\d+\b",
        r"\bi am\s*\d+\b",
        r"\bim\s*\d+\b",
        r"\bi'm\s*\d+\b"
    ]

    return any(re.search(pattern, message) for pattern in age_patterns)


# =========================
# EMOTION SUPPORT KEYWORDS
# =========================
EMOTION_SUPPORT_KEYWORDS = [
    "i feel",
    "i am feeling",
    "frustrated",
    "overwhelmed",
    "tired",
    "sad",
    "burnt out",
    "burned out",
    "unmotivated",
    "giving up",
    "lazy",
    "hopeless",
    "stressed",
    "stress",
    "anxious",
    "worried",
    "i want to quit",
    "i can't do this",
    "i cant do this",
    "no progress",
    "i feel weak",
    "i feel down",
    "i am exhausted",
    "exhausted",
    "discouraged",
    "disappointed",
    "not improving",
    "i feel stuck",
    "stuck",
]


SAVED_BMI_KEYWORDS = [
    "what is my bmi",
    "what's my bmi",
    "my bmi",
    "my current bmi",
    "current bmi",
    "show my bmi",
    "check my bmi",
    "what is my current bmi",
    "what's my current bmi",
    "get my bmi",
    "retrieve my bmi",
    "display my bmi",
    "view my bmi",
    "calculate my bmi",
    "compute my bmi",
    "help me calculate my bmi",
    "help me compute my bmi",
    "my bmi on file",
    "bmi on file",
    "saved bmi",
    "profile bmi",
    "account bmi",
]


DAILY_NET_CALORIE_KEYWORDS = [
    "my daily net calorie",
    "my daily net calories",
    "my daily calorie",
    "my daily calories",
    "my daily calorie goal",
    "my calorie goal",
    "my saved calorie",
    "my saved calories",
    "my current calorie",
    "my current calories",
    "show my daily calorie",
    "show my calorie goal",
    "show my saved calories",
    "view my daily calorie",
    "view my calorie goal",
    "get my daily calorie",
    "get my saved calorie",
    "what is my daily calorie",
    "what's my daily calorie",
    "what is my calorie goal",
    "what's my calorie goal",
    "how many calories is my goal",
    "daily calorie on file",
    "calorie on file",
    "profile calorie",
    "account calorie",
    "my daily goal",
]


WEEKLY_NET_CALORIE_KEYWORDS = [
    "my weekly net calorie",
    "my weekly net calories",
    "weekly net calorie",
    "weekly net calories",
    "weekly calorie goal",
    "my weekly calorie goal",
    "show my weekly calories",
    "show my weekly calorie goal",
    "what is my weekly calorie goal",
    "what's my weekly calorie goal",
    "calculate my weekly net calorie",
    "calculate weekly net calorie",
]


FAQ_KEYWORDS = [
    "faq",
    "faqs",
    "frequently asked",
    "what is fitnessgo",
    "how does fitnessgo",
    "create account",
    "sign up",
    "register",
    "edit profile",
    "update profile",
    "change profile",
    "profile picture",
    "forgot password",
    "reset password",
    "change password",
    "change my password",
    "reset my password",
    "forgot my password",
    "personal data",
    "data secure",
    "log food",
    "food intake",
    "edit food",
    "delete food",
    "activity log",
    "wellness hub",
    "save article",
    "fitness wall",
    "private post",
    "public post",
    "inappropriate content",
    "post removed",
    "account deactivation",
    "use fitnessgo offline",
    "offline",
    "ai fitness buddy",
    "create a new account",
    "make a new account",
    "new account",
    "admin deactivate account",
    "admin deactivate accounts",
    "deactivate account",
    "deactivate accounts",
    "deactivated account",
    "account deactivated",
    "inactive account",
    "not used for 1 year",
    "not used for one year",
    "5 violations",
    "five violations",
    "fitnessgo violations",
]


def _has_manual_bmi_values(message: str) -> bool:
    """True when user typed height/weight values, so BMI should be calculated manually."""
    if not has_height_weight_context(message):
        return False

    data = extract_height_weight(message)
    return bool(data.get("height") or data.get("weight"))

def is_saved_bmi_request(message: str) -> bool:
    """
    Detect if the user wants their saved/current BMI from their account profile.
    Example:
    - "What is my BMI?"
    - "Can you help me compute my BMI?"
    - "Show my current BMI"
    - "Display my BMI on file"

    If the user typed height/weight values, it should calculate manually instead.
    """
    if _has_manual_bmi_values(message):
        return False

    has_bmi_context = contains_phrase(message, [
        "bmi",
        "body mass index"
    ])

    refers_to_saved_profile = contains_phrase(message, [
        "my",
        "current",
        "saved",
        "profile",
        "account",
        "on file",
        "record"
    ])

    wants_bmi_result = contains_phrase(message, [
        "what is",
        "what's",
        "show",
        "check",
        "get",
        "view",
        "display",
        "retrieve",
        "calculate",
        "compute",
        "help me compute",
        "help me calculate"
    ])

    return has_bmi_context and refers_to_saved_profile and wants_bmi_result


def _is_other_person_calorie_request(message: str) -> bool:
    """
    True when the user is asking for another person's calories.
    This prevents phrases like "daily net calorie" from opening the logged-in
    user's saved database goal.
    """
    return contains_phrase(message, [
        "friend", "my friend", "classmate", "student", "client",
        "mother", "father", "sister", "brother", "cousin",
        "someone", "someone else", "another person", "other person",
        "for him", "for her", "for them", "his", "her", "their"
    ])


def _has_manual_calorie_values(message: str) -> bool:
    """
    Detect profile details typed in the message, so the bot calculates using
    those details instead of the database.
    """
    detail_count = 0

    if re.search(r"\b(age\s*[:\-]?\s*\d+|\d+\s*(years?|yrs?)\s*old)\b", message):
        detail_count += 1

    if contains_phrase(message, ["male", "female"]):
        detail_count += 1

    if has_height_weight_context(message):
        data = extract_height_weight(message)
        if data.get("height"):
            detail_count += 1
        if data.get("weight"):
            detail_count += 1

    if extract_activity_level(message):
        detail_count += 1

    if extract_goal_from_text(message):
        detail_count += 1

    return detail_count >= 2


def is_saved_daily_calorie_request(message: str) -> bool:
    """
    Detect when the user wants the logged-in account's saved DailyNetGoal.

    Examples that should use the database:
    - "What is my daily calorie?"
    - "Show my daily calorie goal"
    - "Display my calorie on file"

    Examples that should NOT use the database:
    - "Calculate daily net calorie of my friend"
    - "Calculate daily calorie using age 21 female 160cm 55kg active lose weight"
    """
    has_calorie_context = contains_phrase(message, [
        "calorie", "calories", "kcal", "daily goal", "calorie goal"
    ])

    if not has_calorie_context:
        return False

    if _is_other_person_calorie_request(message):
        return False

    if _has_manual_calorie_values(message):
        return False

    refers_to_saved_profile = contains_phrase(message, [
        "my", "current", "saved", "profile", "account",
        "on file", "record", "database", "db"
    ])

    wants_saved_result = contains_phrase(message, [
        "what is", "what's", "show", "check", "get", "view",
        "display", "retrieve", "tell me", "see", "how many"
    ])

    direct_saved_phrase = contains_phrase(message, DAILY_NET_CALORIE_KEYWORDS)

    return direct_saved_phrase or (refers_to_saved_profile and wants_saved_result)


def is_saved_weekly_calorie_request(message: str) -> bool:
    """Same idea as daily calories, but for the logged-in user's weekly goal."""
    if _is_other_person_calorie_request(message) or _has_manual_calorie_values(message):
        return False

    has_weekly_context = contains_phrase(message, [
        "weekly calorie", "weekly calories",
        "weekly calorie goal", "weekly net calorie", "weekly net calories"
    ])

    refers_to_saved_profile = contains_phrase(message, [
        "my", "current", "saved", "profile", "account", "on file", "record"
    ])

    wants_saved_result = contains_phrase(message, [
        "what is", "what's", "show", "check", "get", "view",
        "display", "retrieve", "tell me", "see", "how many"
    ])

    return has_weekly_context and refers_to_saved_profile and wants_saved_result


def detect_intent(message: str) -> str:
    message = message.lower().strip()

    # punctuation-safe word list
    words = re.findall(r"\b\w+\b", message)

    # =========================
    # CANCEL / RESET
    # =========================
    if message in [
        "cancel",
        "stop",
        "reset",
        "nevermind",
        "never mind",
        "forget it",
        "start over",
        "clear",
        "quit"
    ]:
        return "CANCEL"

    # =========================
    # READ FULL ARTICLE
    # =========================
    if contains_phrase(message, [
        "read more",
        "more details",
        "full article",
        "continue reading",
        "show full article",
        "show more",
        "continue article"
    ]):
        return "READ_MORE_ARTICLE"

    # =========================
    # EMOTION SUPPORT
    # =========================
    if contains_phrase(message, EMOTION_SUPPORT_KEYWORDS):
        return "EMOTION_SUPPORT"

    # ============================================================
    # ACCOUNT-BASED METRICS
    # Must be before HELP so "help me compute my BMI" will not open help message.
    # ============================================================

    if is_saved_weekly_calorie_request(message):
        return "GET_WEEKLY_NET_CALORIE"

    if is_saved_daily_calorie_request(message):
        return "GET_DAILY_NET_CALORIE"

    if is_saved_bmi_request(message):
        return "GET_SAVED_BMI"

    if contains_phrase(message, SAVED_BMI_KEYWORDS) and not _has_manual_bmi_values(message):
        return "GET_SAVED_BMI"

    # =========================
    # MANUAL CALORIE CALCULATION
    # Must be before HELP so "help me calculate daily calorie for my friend"
    # does not open the help message.
    # =========================
    if (
        contains_phrase(message, [
            "calculate", "compute", "estimate",
            "help me calculate", "help me compute"
        ])
        and contains_phrase(message, [
            "calorie", "calories", "kcal",
            "daily calorie", "daily calories",
            "daily net calorie", "daily net calories"
        ])
    ):
        return "CALORIES"

    # =========================
    # HELP / GREETINGS
    # =========================
    if is_greeting_only(message, words):
        return "HELP"

    if contains_phrase(message, [
        "help",
        "what can you do",
        "how to use",
        "commands",
        "features",
        "how does this work",
        "what do you do"
    ]):
        return "HELP"

    # =========================
    # FAQS
    # =========================
    if contains_phrase(message, FAQ_KEYWORDS):
        return "FAQ"

    if detect_faq_context(message):
        return "FAQ"

    # =========================
    # ARTICLES / TIPS
    # =========================
    if contains_phrase(message, [
        "article",
        "articles",
        "tips",
        "guide",
        "advice",
        "information",
        "learn",
        "wellness",
        "health tips",
        "fitness tips",
        "weight loss tips",
        "nutrition tips",
        "healthy lifestyle",
        "recommend article",
        "read article",
        "give me tips",
        "give me advice",
        "health advice",
        "fitness advice"
    ]):
        return "ARTICLES"

    # =========================
    # MOTIVATION
    # =========================
    if contains_phrase(message, [
        "motivate",
        "motivation",
        "inspire",
        "inspiration",
        "motivated",
        "quote",
        "quotes",
        "encourage",
        "encouragement",
        "push me",
        "give me motivation",
        "i need motivation",
        "make me motivated",
        "inspire me",
        "encourage me"
    ]):
        return "MOTIVATION"

    # =========================
    # BMI AUTO-DETECTION / MANUAL BMI
    # =========================
    if contains_phrase(message, [
        "bmi",
        "body mass index",
        "calculate bmi",
    ]):
        return "BMI"

    # Only detect BMI from height/weight if the message has height/weight context.
    if not is_age_only_message(message) and has_height_weight_context(message):
        bmi_data = extract_height_weight(message)

        if bmi_data.get("height") or bmi_data.get("weight"):
            return "BMI"

    # =========================
    # CALORIES / FOOD / DIET
    # =========================
    if extract_activity_level(message):
        return "CALORIES"

    if contains_phrase(message, [
        "calorie",
        "calories",
        "kcal",
        "eat",
        "food",
        "meal",
        "meals",
        "diet",
        "nutrition",
        "protein",
        "carbs",
        "carbohydrates",
        "breakfast",
        "lunch",
        "dinner",
        "snack",
        "snacks",
        "what should i eat",
        "meal plan",
        "diet plan",
        "healthy food",
        "filipino food",
        "how many calories",
        "daily calories",
        "calorie goal",
        "daily calorie goal",
        "what food",
        "what meal",
        "food suggestion",
        "meal suggestion"
    ]):
        return "CALORIES"

    # =========================
    # WORKOUT AUTO-DETECTION
    # =========================
    workout_keywords = [
        "workout",
        "workouts",
        "exercise",
        "exercises",
        "training",
        "train",
        "fitness plan",
        "exercise plan",
        "routine",
        "workout plan",
        "program",
        "build muscle",
        "gain muscle",
        "gain muscles",
        "build muscles",
        "muscle gain",
        "strength",
        "strength training",
        "get stronger",
        "get toned",
        "lose weight",
        "weight loss",
        "fat loss",
        "burn fat",
        "belly fat",
        "slim down",
        "get fit",
        "keep fit",
        "stay fit",
        "beginner workout",
        "intermediate workout",
        "advanced workout",
        "home workout",
        "bodyweight workout",
        "cardio",
        "abs",
        "legs",
        "arms",
        "chest",
        "back workout",
        "leg workout",
        "arm workout",
        "chest workout",
        "abs workout"
    ]

    if contains_phrase(message, workout_keywords):
        return "WORKOUT"

    if extract_goal_from_text(message) or extract_level_from_text(message):
        return "WORKOUT"

    # =========================
    # FALLBACK
    # =========================
    return "UNKNOWN"
