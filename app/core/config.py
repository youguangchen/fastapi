# 程序基本配置，读取.env文件中的配置项。供整个项目使用，相当与整个项目的配置中兴
from pydantic_settings import BaseSettings,SettingsConfigDict

class Settings(BaseSettings):
    # 告诉pydantic_setting去哪里读配置文件
    model_config = SettingsConfigDict(env_file=".env",env_file_encoding="utf-8")

    fast_profile: str = "./file"

    db_host: str = "localhost"
    db_port: int = 3306
    db_name: str = "fastapi"
    db_user: str = "root"
    db_password: str = "123456"


    server_port: int = 8111

    token_header: str = "S"
    token_secret: str = "S"
    token_expire_time: int = 3000

    @property
    def db_url(self) -> str:

        return (
            f"mysql+pymysql://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}?charset=utf8mb4"

        )
settings = Settings()
