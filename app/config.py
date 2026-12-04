"""Environment settings. Keep credentials server side."""
import os
from dataclasses import dataclass, field


@dataclass
class Settings:
    database_url: str = field(default_factory=lambda: os.getenv("NEXORA_DATABASE_URL", "sqlite:///var/nexora.sqlite3"))
    public_origin: str = field(default_factory=lambda: os.getenv("NEXORA_PUBLIC_ORIGIN", "http://localhost:5173").rstrip("/"))
    secure_cookie: bool = field(default_factory=lambda: os.getenv("NEXORA_COOKIE_SECURE", "false") == "true")
    demo_enabled: bool = field(default_factory=lambda: os.getenv("NEXORA_DEMO_ENABLED", "true") == "true")
    boards: str = field(default_factory=lambda: os.getenv("NEXORA_GREENHOUSE_BOARDS", "cloudflare=Cloudflare,figma=Figma,groww=Groww,rubrik=Rubrik,towerresearchcapital=Tower Research Capital,janestreet=Jane Street,stripe=Stripe"))
    parser: str = field(default_factory=lambda: os.getenv("NEXORA_RESUME_PARSER", "local"))
    ai_provider: str = field(default_factory=lambda: os.getenv("NEXORA_AI_PROVIDER", "none"))
    ai_base: str = field(default_factory=lambda: os.getenv("NEXORA_AI_BASE_URL", "https://api.openai.com/v1"))
    ai_key: str = field(default_factory=lambda: os.getenv("NEXORA_AI_API_KEY", ""), repr=False)
    ai_model: str = field(default_factory=lambda: os.getenv("NEXORA_AI_MODEL", ""))
    ai_timeout: float = field(default_factory=lambda: float(os.getenv("NEXORA_AI_TIMEOUT", "12")))
    ai_retries: int = field(default_factory=lambda: int(os.getenv("NEXORA_AI_RETRIES", "1")))
    ai_limit: int = field(default_factory=lambda: int(os.getenv("NEXORA_AI_LIMIT_PER_MIN", "4")))
    deepseek_secrets_dir: str = field(default_factory=lambda: os.getenv("NEXORA_DEEPSEEK_SECRETS_DIR", ""))
    reddit_client_id: str = field(default_factory=lambda: os.getenv("NEXORA_REDDIT_CLIENT_ID", ""), repr=False)
    reddit_client_secret: str = field(default_factory=lambda: os.getenv("NEXORA_REDDIT_CLIENT_SECRET", ""), repr=False)
    reddit_user_agent: str = field(default_factory=lambda: os.getenv("NEXORA_REDDIT_USER_AGENT", ""))
    refresh_max_age: int = field(default_factory=lambda: int(os.getenv("NEXORA_BOARDS_MAX_AGE_MINUTES", "60")))
    agentrouter_model: str = field(default_factory=lambda: os.getenv("NEXORA_AGENTROUTER_MODEL", "deepseek-v4-flash"))
    lever_boards: str = field(default_factory=lambda: os.getenv("NEXORA_LEVER_BOARDS", "spotify=Spotify,zoox=Zoox,palantir=Palantir"))
    ashby_boards: str = field(default_factory=lambda: os.getenv("NEXORA_ASHBY_BOARDS", "notion=Notion"))
    background_refresh: int = field(default_factory=lambda: int(os.getenv("NEXORA_BACKGROUND_REFRESH_MINUTES", "0")))
