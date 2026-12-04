"""Interview turns and small, answer-key skill checks."""
import json

from pydantic import BaseModel, Field

from app.services import deepseek

CHECKS = {
    "python": ("What is the value of len({1, 1, 2}) in Python? Enter one number.", "2",
               "A set keeps each distinct value once, so it contains 1 and 2."),
    "sql": ("A table has four rows, with two NULL values in column price. What does COUNT(price) return?", "2",
            "COUNT(column) excludes NULL values. COUNT(*) would return four."),
    "probability": ("For two independent fair coin tosses, what is the probability of two heads? Enter a fraction.", "1/4",
                    "The probability is 1/2 × 1/2."),
    "c++": ("For std::vector<int> with size 3, what is the largest valid index? Enter a number.", "2",
            "Vector indexing starts at zero, so the valid indices are 0, 1 and 2."),
    "dsa": ("Binary search repeatedly halves a sorted range. What is its worst-case time complexity in Big O?", "o(logn)",
            "Each step halves the range, requiring a logarithmic number of steps."),
}
ALIASES = {"data structures": "dsa", "cpp": "c++"}


class Turn(BaseModel):
    feedback: str = Field(default="", max_length=1500)
    question: str = Field(default="", max_length=1200)


def evaluate(topic, answer):
    key = topic
    _, expected, reason = CHECKS[key]
    given = answer.strip().casefold().replace(" ", "").rstrip(".")
    accepted = {expected}
    if key == "probability":
        accepted |= {"0.25", "25%"}
    if key == "dsa":
        accepted |= {"o(log(n))", "logn", "log(n)"}
    return given in accepted, reason


def interview_turn(key, topic, profile, job, question="", answer="", last=False):
    instructions = ("You are running an AI-generated mock interview for an Indian college student. "
                    "Use only the stated job facts and student's experience as context. "
                    "Return JSON with feedback and question. If an answer is present, assess correctness, "
                    "explain any specific mistake and suggest improvement. For code or maths, reason through "
                    "a small example and avoid claiming you executed code. Ask one relevant question, adapting "
                    "to the last answer, or use an empty question if this is the last turn. "
                    "Never claim these questions were asked by any company.")
    data = {"topic": topic, "profile": profile, "job": job, "question": question, "answer": answer, "last": last}
    result = deepseek.complete(key, [{"role": "system", "content": instructions},
                               {"role": "user", "content": json.dumps(data, ensure_ascii=False)}], structured=True)
    try:
        turn = Turn.model_validate(result)
        if (not answer and not turn.question.strip()) or (answer and not turn.feedback.strip()) or (not last and not turn.question.strip()):
            raise ValueError("Incomplete interview reply")
        return turn
    except ValueError:
        raise deepseek.ProviderError("The AI could not finish this interview turn. Try again.") from None
