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
    resume_supported: bool = False


class ProfileData(BaseModel):
    name: Short = ""
    university: Short = ""
    degree: Short = ""
    branch: Short = ""
    academic_year: int | None = Field(None, ge=1, le=12)
    graduation_year: int | None = Field(None, ge=1950, le=2100)
    location: Short = ""
    preferred_location: Short = ""
    preferred_workplace: Literal["", "Remote", "Hybrid", "On-site"] = ""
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
    days: int | None = Field(None, ge=1, le=84)


class TaskInput(BaseModel):
    done: bool | None = None
    notes: str | None = Field(None, max_length=2500)


class ApplicationInput(BaseModel):
    status: Stages = "Saved"
    notes: str | None = Field(None, max_length=5000)
    checklist: list[Short] | None = Field(None, max_length=20)
    reminder_on: date | None = None
    assessment_on: date | None = None
    interview_on: date | None = None
    applied_on: date | None = None
    links: list[Note] | None = Field(None, max_length=12)

    @field_validator("links")
    @classmethod
    def link_format(cls, items):
        from app.services.sources import safe_url
        if items is not None and any(not safe_url(item) for item in items):
            raise ValueError("Use full HTTPS links on separate lines.")
        return items


class CertificateInput(BaseModel):
    title: Short = Field(min_length=2, max_length=200)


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


class DeepSeekInput(BaseModel):
    provider: Literal["deepseek", "agentrouter"] = "deepseek"
    model: Literal["deepseek-v4-flash", "deepseek-v4.1-flash"] | None = None
    route: Literal["openai", "messages", "claude"] = "openai"
    key: str = Field(min_length=10, max_length=256, pattern=r"^[A-Za-z0-9_-]+$")


class ChatInput(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    job_id: Short | None = None
    confirm: Literal["approve", "cancel"] | None = None
    confirmation_id: str | None = Field(None, pattern=r"^[a-f0-9]{32}$")
    focus: Literal["profile", "stretch", "skills", "interview", "interview_sources", "plan", "resume", "job"] | None = None

    @field_validator("message")
    @classmethod
    def nonblank(cls, value):
        if not value.strip():
            raise ValueError("Enter a message.")
        return value.strip()


class SearchFilters(BaseModel):
    role: Short | None = None
    company: Short | None = None
    location: Short | None = None
    employment: Literal["Internship", "Full-time", "Part-time", "Contract", "Temporary"] | None = None
    workplace: Literal["Remote", "Hybrid", "On-site"] | None = None
    exclude_internships: bool = False
    years: list[Annotated[int, Field(ge=1950, le=2100)]] | None = Field(None, max_length=12)
    skills: list[Short] | None = Field(None, max_length=15)
    required_skills: list[Short] | None = Field(None, max_length=15)
    minimum_monthly_inr: int | None = Field(None, ge=0, le=100000000)
    no_experience: bool | None = None
    prefer_paid: bool | None = None
    sort: Literal["fit", "pay", "recent"] | None = None


class ChatIntent(BaseModel):
    action: Literal["ask", "search", "career", "job", "compare", "prepare", "interview", "resume", "project", "plan", "applications", "save", "reminder", "evidence", "apply", "update_application", "mock_interview", "assess_skill", "profile_update"]
    question: Short | None = None
    assumptions: list[Short] = Field(default_factory=list, max_length=8)
    filters: SearchFilters = Field(default_factory=SearchFilters)
    reset_search: bool = False
    references: list[Annotated[int, Field(ge=1, le=50000)]] = Field(default_factory=list, max_length=5)
    company: Short | None = None
    role: Short | None = None
    career_id: Short | None = None
    career_interests: list[Short] = Field(default_factory=list, max_length=12)
    days: int | None = Field(None, ge=1, le=84)
    minutes: int | None = Field(None, ge=10, le=240)
    study_style: Literal["hands-on", "reading"] | None = None
    difficulty: Literal["beginner", "intermediate", "advanced"] | None = None
    application_status: Stages | None = None
    interview_topic: Short | None = None
    reminder_date: date | None = Field(None, alias="date")
    reminder_type: Literal["follow-up", "assessment", "interview"] | None = None

    profile_patch: dict = Field(default_factory=dict, max_length=15)
    attachment: Literal["resume", "certificate"] | None = None
