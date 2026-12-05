"""Interview turns and small, answer-key skill checks."""
import json
import re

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
ALIASES = {"data structures": "dsa", "data structures and algorithms": "dsa", "cpp": "c++"}
STOP_COMMANDS = {"stop", "cancel", "stop interview", "end interview", "cancel practice"}


def check_topic(value):
    key = value.strip().casefold()
    return ALIASES.get(key, key)


def local_check(message):
    request = re.fullmatch(r"check (?:my )?(.+)", message.strip().rstrip(".!?"), re.I)
    topic = check_topic(request[1]) if request else None
    return topic if topic in CHECKS else None


# The software questions adapt DeepInterview's generic software engineer intern playbook.
# See docs/DeepInterview-LICENSE.txt and docs/DeepInterview-NOTICE.txt.
def practice_questions(role):
    if re.search(r"\b(?:quant|quantitative|trad(?:er|ing)|probability)\b", role, re.I):
        return ["Roll two fair dice. What is the chance their total is at least 10? Explain how you counted.",
                "A fair coin is flipped three times. What is the chance of two heads given that the first flip was heads?"]
    if re.search(r"\b(?:data|machine learning|analytics|analyst)\b", role, re.I):
        return ["A table has duplicate orders and missing prices. How would you check the data before calculating monthly revenue?",
                "How would you tell whether a prediction model improved after using a new feature?"]
    return ["Tell me about a project you enjoyed. What did you build yourself, and how did you check that it worked?",
            "Given a list of numbers and a target, how would you find two numbers that add up to the target?"]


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
                    "Return JSON with feedback and question. Keep feedback to three short sentences. If an answer is present, assess correctness, "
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
