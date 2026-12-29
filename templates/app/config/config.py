"""Cấu hình của service.

Ưu tiên từ cao xuống thấp: biến môi trường > `.env` > `config.yaml`.
Biến môi trường đặt tên `<NHÓM>_<KHÓA>`, ví dụ `LOG_LEVEL` ghi đè `log.level`.

Cách dùng:
    from app.config.config import get_settings
    settings = get_settings()
    settings.log.level, settings.storage.uploads_dir

Thêm nhóm mới: tạo class con của `BaseModel`, khai báo trong `Settings`, thêm giá trị vào
`config.yaml`. Key bí mật khai báo kiểu `SecretStr`, chỉ đặt trong `.env`.
"""
from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field, ValidationError, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict, YamlConfigSettingsSource

CONFIG_DIR = Path(__file__).resolve().parent
APP_DIR = CONFIG_DIR.parent
PROJECT_ROOT = APP_DIR.parent
PROMPTS_DIR = APP_DIR / "prompts"
CONFIG_FILE = CONFIG_DIR / "config.yaml"
ENV_FILE = PROJECT_ROOT / ".env"


class AppConfig(BaseModel):
    name: str
    env: Literal["dev", "staging", "prod"]


class LogConfig(BaseModel):
    level: Literal["DEBUG", "INFO", "WARNING", "ERROR"]
    retention_days: int = Field(ge=1)
    file_enabled: bool


class StorageConfig(BaseModel):
    """Đường dẫn lưu trữ: `assets/` chỉ đọc, `runtime/` do app ghi khi chạy."""

    dir: Path

    @field_validator("dir")
    @classmethod
    def _resolve_from_project_root(cls, value: Path) -> Path:
        # NOTE: để đường dẫn không phụ thuộc thư mục đang đứng khi chạy lệnh.
        return (PROJECT_ROOT / value).resolve()

    @property
    def weights_dir(self) -> Path:
        return self.dir / "assets" / "weights"

    @property
    def knowledge_dir(self) -> Path:
        return self.dir / "assets" / "knowledge"

    @property
    def logs_dir(self) -> Path:
        return self.dir / "runtime" / "logs"

    @property
    def uploads_dir(self) -> Path:
        return self.dir / "runtime" / "uploads"

    @property
    def outputs_dir(self) -> Path:
        return self.dir / "runtime" / "outputs"

    @property
    def tmp_dir(self) -> Path:
        return self.dir / "runtime" / "tmp"

    def create_runtime_dirs(self) -> None:
        """Tạo các thư mục runtime còn thiếu, ví dụ khi container mount volume rỗng."""
        for directory in (self.logs_dir, self.uploads_dir, self.outputs_dir, self.tmp_dir):
            directory.mkdir(parents=True, exist_ok=True)


class Settings(BaseSettings):
    app: AppConfig
    log: LogConfig
    storage: StorageConfig

    model_config = SettingsConfigDict(
        yaml_file=CONFIG_FILE,
        yaml_file_encoding="utf-8",
        env_file=ENV_FILE,
        env_file_encoding="utf-8",
        env_nested_delimiter="_",
        # NOTE: chỉ tách ở dấu "_" đầu tiên sau tên nhóm, để LOG_RETENTION_DAYS thành log.retention_days.
        env_nested_max_split=1,
        env_ignore_empty=True,
        extra="ignore",
    )

    @classmethod
    def settings_customise_sources(
        cls, settings_cls, init_settings, env_settings, dotenv_settings, file_secret_settings
    ):
        # NOTE: nguồn đứng trước được ưu tiên hơn.
        yaml_settings = YamlConfigSettingsSource(settings_cls)
        return init_settings, env_settings, dotenv_settings, yaml_settings


@lru_cache
def get_settings() -> Settings:
    """Trả về cấu hình, chỉ đọc một lần; sửa cấu hình thì khởi động lại service.

    Cấu hình thiếu hoặc sai thì báo lỗi kèm tên từng biến môi trường.
    """
    try:
        return Settings()
    except ValidationError as error:
        message = _describe_errors(error)
    # NOTE: raise ngoài `except` để traceback không kèm lỗi gốc, vì lỗi gốc in cả giá trị đã nhập.
    raise RuntimeError(message)


def _describe_errors(error: ValidationError) -> str:
    """Đổi lỗi của pydantic thành danh sách tên biến môi trường cần sửa."""
    lines = ["Cấu hình chưa hợp lệ, kiểm tra .env hoặc app/config/config.yaml:"]
    for detail in error.errors():
        env_name = "_".join(str(part) for part in detail["loc"]).upper()
        lines.append(f"- {env_name}: {detail['msg']}")
    return "\n".join(lines)
