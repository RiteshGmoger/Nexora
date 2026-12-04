import re
from datetime import date
from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints, field_validator

Short = Annotated[str, StringConstraints(strip_whitespace=True, max_length=230)]
Note = Annotated[str, StringConstraints(strip_whitespace=True, max_length=450)]
Stages = Literal["Saved", "Preparing", "Applied", "Assessment", "Interview", "Shortlisted", "Offer", "Rejected", "Withdrawn"]


class Login(BaseModel):
    email: str = Field(max_length=254)
    password: str = Field(min_length=8, max_length=128)

    @field_validator("email")
    @classmethod
    def email_shape(cls, value):
        value = value.strip().lower()
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", value):
            raise ValueError("Enter a valid email address.")
        return value


class Register(Login):
    name: Short = Field(min_length=1, max_length=100)


class Skill(BaseModel):
    name: Short = Field(min_length=1, max_length=80)
    evidence: Note = ""


class ProfileData(BaseModel):
    name: Short = ""
    university: Short = ""
    degree: Short = ""
    branch: Short = ""
    academic_year: int | None = Field(None, ge=1, le=12)
    graduation_year: int | None = Field(None, ge=1950, le=2100)
    location: Short = ""
    preferred_location: Short = ""
    interests: list[Short] = Field(default_factory=list, max_length=24)
    industries: list[Short] = Field(default_factory=list, max_length=24)
    employment: Short = ""
    target: Short = ""
    education: list[Note] = Field(default_factory=list, max_length=24)
    experience: list[Note] = Field(default_factory=list, max_length=24)
    experience_years: float | None = Field(None, ge=0, le=80)
    projects: list[Note] = Field(default_factory=list, max_length=24)
    certifications: list[Note] = Field(default_factory=list, max_length=24)
    achievements: list[Note] = Field(default_factory=list, max_length=24)
    links: list[Note] = Field(default_factory=list, max_length=24)
    skills: list[Skill] = Field(default_factory=list, max_length=70)

    @field_validator("skills")
    @classmethod
    def unique_skills(cls, skills):
        return list({skill.name.casefold(): skill for skill in skills}.values())


class CareerInput(BaseModel):
    interests: list[Short] = Field(default_factory=list, max_length=24)
    strengths: list[Short] = Field(default_factory=list, max_length=12)
    goal: Short = ""


class PlanInput(BaseModel):
    role: Short
    weeks: int = Field(4, ge=1, le=12)
    minutes: int = Field(30, ge=10, le=240)
    style: Literal["hands-on", "reading"] = "hands-on"
    opportunity_id: Short | None = None


class TaskInput(BaseModel):
    done: bool | None = None
    notes: str | None = Field(None, max_length=2500)


class ApplicationInput(BaseModel):
    status: Stages = "Saved"
    notes: str | None = Field(None, max_length=5000)
    checklist: list[Short] | None = Field(None, max_length=20)
    reminder_on: date | None = None
    assessment_on: date | None = None


class ReminderRead(BaseModel):
    key: str = Field(pattern=r"^[a-f0-9]{64}$")


class CoachInput(BaseModel):
    mode: Literal["resume", "cover-letter", "interview"]
    text: str = Field(min_length=1, max_length=4500)
    target: Short = ""
    external_consent: bool = False


class InterviewStart(BaseModel):
    topic: Literal["Technical", "DSA", "Probability", "Computer science", "Behavioral", "Projects"]


class InterviewAnswer(BaseModel):
    answer: str = Field(min_length=8, max_length=4500)
    index: int = Field(ge=0, le=20)
