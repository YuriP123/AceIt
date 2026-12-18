"""The GPA bot: answers chat questions about your courses."""

from __future__ import annotations

import re
from typing import Any, Iterable

import pandas as pd

from lib import gpa

HELP_TEXT = """I can answer questions about your grades. Try:
- "What's my GPA?"
- "What do I need to get a 3.5?"
- "What if I get an A in Biology?"
- "Which classes are in progress?"

I can explain your current GPA, calculate a target GPA, estimate how a future
letter grade would affect your GPA, or list the classes that still need grades.

You can also ask follow-up questions in the same conversation. Add or change
courses in the table and I will use the latest grades."""

SUGGESTIONS = [
    "What's my GPA?",
    "What do I need to get a 3.5?",
    "What if I get an A in Biology?",
]

INTENT_KEYWORDS: dict[str, list[str]] = {
    "help": ["help", "what can you do"],
    "what_if": ["what if", "if i get", "if i got", "fail", "failing", "flunk"],
    "need": [
        "need",
        "reach",
        "to get a",
        "how can i get",
        "how do i get",
        "how can i reach",
        "how do i reach",
        "finish with",
        "end with",
        "at the end",
        "end of the semester",
        "end semester",
    ],
    "courses": ["in progress", "classes", "courses", "left"],
    "gpa": ["gpa", "average", "doing", "grades"],
}


def detect_intent(prompt: str) -> str | None:
    text = prompt.lower()
    for intent, keywords in INTENT_KEYWORDS.items():
        if any(keyword in text for keyword in keywords):
            return intent
    return None


def find_target_gpa(prompt: str) -> float | None:
    matches = re.findall(r"\b\d+(?:\.\d+)?\b", prompt)
    if not matches:
        return None

    # Prefer a GPA-looking decimal in the 0.0–4.0 range.
    for text in reversed(matches):
        value = float(text)
        if "." in text and 0 <= value <= 4:
            return value
    for text in reversed(matches):
        value = float(text)
        if 0 <= value <= 4:
            return value
    return None


def find_letter(prompt: str) -> str | None:
    text = prompt.lower()
    outcomes = {
        "fail": "F",
        "failing": "F",
        "flunk": "F",
    }
    for phrase, grade in outcomes.items():
        if re.search(rf"\b{phrase}\b", text):
            if grade == "P":
                return "P"
            return grade

    words = re.findall(r"[a-z]+[+-]?", prompt.lower())
    for i, word in enumerate(words[:-1]):
        nxt = words[i + 1].upper()
        if word not in ("get", "got", "an", "a") or nxt not in gpa.GRADE_POINTS:
            continue
        if nxt == "A" and i + 2 < len(words) and words[i + 2].upper() in gpa.GRADE_POINTS:
            continue
        return nxt
    return None


def find_course(prompt: str, courses: list[str]) -> str | None:
    text = prompt.lower()
    words = set(re.findall(r"[a-z]+", text))
    for course in courses:
        if course.lower() in text:
            return course
    for course in courses:
        if any(len(w) >= 4 and w in words for w in re.findall(r"[a-z]+", course.lower())):
            return course
    return None


def _history_text(history: Iterable[Any] | None) -> str:
    if history is None:
        return ""

    parts: list[str] = []
    for message in history:
        if isinstance(message, dict):
            content = message.get("content")
        else:
            content = getattr(message, "content", None)
        if content:
            parts.append(str(content))
    return " ".join(parts[-8:])


def _with_history(prompt: str, courses: pd.DataFrame, history: Iterable[Any] | None) -> tuple[str, str | None]:
    """Add course context from recent chat turns to a follow-up prompt."""
    course_names = courses["course"].tolist()
    course = find_course(prompt, course_names)
    history_text = _history_text(history)

    if course is None:
        for recent_course in reversed(course_names):
            if recent_course.lower() in history_text.lower():
                course = recent_course
                break

    has_pronoun = any(word in prompt.lower().split() for word in ("it", "that", "this"))
    if course is not None and (find_course(prompt, course_names) is None or has_pronoun):
        prompt = f"{prompt} in {course}"

    return prompt, history_text


def answer_gpa(courses: pd.DataFrame) -> str:
    current = gpa.gpa(courses)
    if current is None:
        return (
            "You do not have any graded classes yet, so a GPA cannot be calculated at "
            "this time.\n\nAdd a letter grade to at least one course in the table, or "
            "add a new graded course. Your GPA will update automatically as soon as "
            "the grade is included."
        )

    graded = gpa.graded(courses)
    in_progress = gpa.in_progress(courses)
    credits = graded["credits"].sum()
    left = len(in_progress)
    answer = (
        f"Your current GPA is **{current:.2f}**.\n\n"
        f"It is calculated from **{credits:g} graded credits** using the grade-point "
        f"values in the course table. "
    )
    if left:
        answer += (
            f"You also have **{left} class{'es' if left > 1 else ''}** still in progress "
            f"with **{in_progress['credits'].sum():g} credits**. "
            "Those credits will not change your GPA until you assign them a grade."
        )
    else:
        answer += "You do not have any in-progress classes, so this GPA is final for your current course table."
    return answer


def answer_need(courses: pd.DataFrame, prompt: str) -> str:
    target = find_target_gpa(prompt)
    if target is None:
        return (
            "What GPA are you aiming for? Include a target from 0.0 to 4.0 in your "
            'message, for example: "What do I need to get a 3.5?"\n\n'
            "I will compare that target with your graded credits and calculate the "
            "average grade needed in your in-progress classes."
        )
    if not 0 <= target <= 4:
        return (
            f"{target:.2f} is outside the GPA range. GPA values go from **0.0 to 4.0**. "
            "Please choose a target in that range, such as 2.5 or 3.5."
        )
    needed = gpa.points_needed(courses, target)
    if needed is None:
        current = gpa.gpa(courses)
        if current is None:
            return "There are no graded classes yet, so there is no current GPA to compare with a target."
        return (
            f"All of your classes already have grades, so your GPA is final at "
            f"**{current:.2f}** for the courses in the table. There are no remaining "
            "credits available to raise or lower that target."
        )
    names = ", ".join(gpa.in_progress(courses)["course"])
    if needed > 4:
        best = gpa.best_possible_gpa(courses)
        return (
            f"A **{target:.2f}** GPA is not reachable with the remaining credits. "
            f"Earning straight A grades in **{names}** would raise the GPA to about "
            f"**{best:.2f}**, which is still below your goal.\n\n"
            "To reach a higher target, you would need additional graded credits or "
            "other changes to your course list."
        )
    if needed <= 0:
        return (
            f"Your target of **{target:.2f}** is already safe. Any regular passing "
            f"grades in **{names}** should keep your GPA at or above the target.\n\n"
            "The result is already guaranteed by your current graded credits, but "
            "strong grades can still raise your GPA further."
        )
    letter = gpa.min_letter(needed)
    return (
        f"To reach a **{target:.2f}** GPA, you need to average **{needed:.2f} grade points** "
        f"across **{names}**.\n\n"
        f"That corresponds to approximately **{letter}** or better as a weighted average. "
        "Because courses can have different credit counts, higher-credit classes have "
        "a larger effect on whether you reach the target."
    )


def answer_what_if(courses: pd.DataFrame, prompt: str) -> str:
    course = find_course(prompt, courses["course"].tolist())
    letter = find_letter(prompt)
    if course is None:
        return (
            "Which class are you asking about? Use the exact course name from the table, "
            'for example: "What if I get an A in Biology?"\n\n'
            "Then I can calculate how that grade would change your GPA."
        )
    if letter is None:
        return (
            f'Which grade would you like to try for **{course}**? '
            f'For example: "What if I get a B+ in {course}?"\n\n'
            "You can use any grade from A through F."
        )
    new = gpa.gpa_if(courses, course, letter)
    current = gpa.gpa(courses)
    course_row = courses.loc[courses["course"] == course].iloc[0]
    credits = course_row["credits"]

    if current is None:
        answer = (
            f"If you earn a **{letter}** in **{course}**, your projected GPA would be "
            f"**{new:.2f}**.\n\n"
        )
    else:
        change = new - current
        direction = "increase" if change > 0 else "decrease" if change < 0 else "stay the same"
        answer = (
            f"If you earn a **{letter}** in **{course}**, your projected GPA would be "
            f"**{new:.2f}**, compared with **{current:.2f}** now.\n\n"
            f"That would {direction} "
            f"{f'your GPA by **{abs(change):.2f} points**' if change != 0 else 'change your GPA at this stage'}."
        )
    if letter == "F":
        answer += (
            "\n\nAn F has **0.0 grade points**. It would count as a failed course and "
            "would lower your GPA and would not count toward passing credits."
        )
    return answer + (
        f"\n\n{course} is worth **{credits:g} credits**, so its weight in the calculation "
        "depends on the credits of all of your other classes."
    )


def answer_courses(courses: pd.DataFrame) -> str:
    left = gpa.in_progress(courses)
    if left.empty:
        return (
            "All of your classes have grades in the course table.\n\n"
            "There are no remaining in-progress credits to include in a what-if or "
            "target-GPA calculation. Your current GPA is based on all of your courses."
        )
    lines = [f"- {row.course} ({row.credits:g} credits)" for row in left.itertuples()]
    total = left["credits"].sum()
    return (
        f"You have **{len(left)} class{'es' if len(left) > 1 else ''}** still in "
        f"progress, totaling **{total:g} credits**:\n\n"
        + "\n".join(lines)
        + "\n\nThese classes do not contribute to your GPA yet. Add their final letter "
        "grades in the table to include them in the calculation."
    )


def reply(
    prompt: str,
    courses: pd.DataFrame,
    history: Iterable[Any] | None = None,
) -> str:
    prompt, history_text = _with_history(prompt, courses, history)
    intent = detect_intent(prompt)

    if intent is None:
        recent_intent = detect_intent(history_text)
        if recent_intent == "what_if" and find_letter(prompt):
            intent = "what_if"
        elif recent_intent == "need" and find_target_gpa(prompt):
            intent = "need"

    if intent == "help":
        return HELP_TEXT
    if intent == "what_if":
        return answer_what_if(courses, prompt)
    if intent == "need":
        return answer_need(courses, prompt)
    if intent == "courses":
        return answer_courses(courses)
    if intent == "gpa":
        return answer_gpa(courses)
    return (
        "I did not recognize that question. I can help with current GPA, target GPA, "
        "what-if grades, and in-progress classes.\n\n"
        "Try **help** to see a list of examples, or ask something like "
        '"What do I need to get a 3.5?"'
    )
