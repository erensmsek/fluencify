from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Uygulama ayarları. Değerler ortam değişkenlerinden (.env) okunur."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://fluencify:fluencify@localhost:5432/fluencify"
    test_database_url: str = (
        "postgresql+psycopg://fluencify:fluencify@localhost:5432/fluencify_test"
    )

    jwt_secret: str = "change-me"
    jwt_algorithm: str = "HS256"
    jwt_ttl_minutes: int = 60
    cookie_name: str = "fluencify_token"
    cookie_secure: bool = False

    login_max_failures: int = 5
    login_lock_minutes: int = 5

    content_dir: str = "/content"
    content_include_drafts: bool = False
    # Geliştirme: content/_examples görevleri de yüklensin mi (P02-T09)
    content_include_examples: bool = False

    worker_poll_seconds: float = 2.0

    # --- Yapay zekâ: LLM gateway (P04-T01, 04 §2) ---
    # Yalnızca ücretsiz açık modeller. Anahtarlar yalnızca .env dosyasında durur.
    # Sıra P04-T09 ölçümüyle belirlendi (20/20 ≤ 60 sn); .env içindeki değer bunu ezer.
    llm_provider_chain: str = "groq,groq_alt,cloudflare,openrouter,ollama"
    # Boşsa api/app/ai/models.yaml kullanılır.
    llm_model_map_file: str = ""
    llm_timeout_seconds: float = 45.0
    # 429/5xx/zaman aşımında aynı sağlayıcıda kaç kez daha denensin (sonra sıradakine geçilir)
    llm_max_retries: int = 1
    llm_backoff_seconds: float = 1.0
    # Bir değerlendirmenin toplam süre bütçesi (P04-T09): bu süre dolunca yeni deneme veya
    # sıradaki sağlayıcı başlatılmaz; süren isteğin zaman aşımı kalan süreye göre kısalır.
    llm_deadline_seconds: float = 60.0
    llm_temperature: float = 0.2
    groq_api_key: str = ""
    openrouter_api_key: str = ""
    cloudflare_account_id: str = ""
    cloudflare_api_token: str = ""
    ollama_base_url: str = ""
    ai_cache_enabled: bool = True
    # true: önbellekte bu girdiye ait herhangi bir yanıt varsa API çağrılmaz (demo güvencesi)
    demo_mode: bool = False
    # Demo hesapları (P07-T02, `python -m app.demo.reset`). Şifreler yalnızca .env'de.
    demo_lernende_email: str = "demo.lernende@example.de"
    demo_lernende_password: str = ""
    demo_fortgeschritten_email: str = "demo.fortgeschritten@example.de"
    demo_fortgeschritten_password: str = ""
    # P24: öğretmen demo hesabı ("Frau Weber"). Şifre boşsa öğretmen ve sınıf verisi atlanır.
    demo_lehrkraft_email: str = "demo.lehrkraft@example.de"
    demo_lehrkraft_password: str = ""

    # --- Konuşma: STT ve yükleme (P05-T03, 04 §5) ---
    # Sıra: soldan sağa. groq → GROQ_API_KEY gerekir; local → STT_LOCAL_URL (stt-local servisi).
    stt_provider_chain: str = "groq,local"
    stt_groq_model: str = "whisper-large-v3"
    stt_local_url: str = ""  # ör. http://stt-local:9000/v1 (docker compose --profile stt-local)
    stt_local_model: str = "small"
    stt_timeout_seconds: float = 60.0
    stt_local_timeout_seconds: float = 300.0  # CPU'da 3 dk'lık kayıt birkaç dakika sürebilir
    # API ve worker'ın paylaştığı geçici ses klasörü; dosyalar transkriptten sonra silinir.
    speech_upload_dir: str = "/data/speech"
    speech_max_bytes: int = 10 * 1024 * 1024
    speech_max_seconds: float = 180.0
    # Bir sebeple işlenmeden kalan ses dosyaları bu süreden sonra silinir (worker).
    speech_orphan_hours: float = 24.0

    # --- LanguageTool (P04-T03, 04 §1) ---
    languagetool_url: str = "http://languagetool:8010"
    languagetool_timeout_seconds: float = 20.0
    # Virgülle ayrılmış ek filtreler (varsayılan liste: app/ai/languagetool.py)
    languagetool_ignore_categories: str = ""
    languagetool_ignore_rules: str = ""


@lru_cache
def get_settings() -> Settings:
    return Settings()
