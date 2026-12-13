# 程序基本配置：读取 .env 文件中的配置项，供整个项目统一使用
# 用法：其它模块 from app.core.config import settings，然后用 settings.xxx 取值

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """全局配置类：字段自动对应 .env 里的大写变量（大小写不敏感）。

    比如 .env 里的 DB_HOST=localhost 会自动填到下面的 db_host 字段。
    """

    # 告诉 pydantic-settings 去哪里读配置文件
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    # ---- 文件相关 ----
    fast_profile: str = "./file"  # 上传/静态文件存放目录

    # ---- 数据库相关 ----
    db_host: str = "localhost"  # 数据库地址
    db_port: int = 3306  # 数据库端口
    db_name: str = "fastapi"  # 数据库名
    db_user: str = "root"  # 数据库用户名
    db_password: str = "123456"  # 数据库密码

    # ---- 服务器相关 ----
    server_port: int = 8111  # 服务启动端口

    # ---- Token 相关 ----
    token_header: str = "S"  # 请求头里携带 token 的字段名
    token_secret: str = "S"  # 加密/解密 token 的密钥
    token_expire_time: int = 3000  # token 有效期

    @property
    def db_url(self) -> str:
        """SQLAlchemy 连接串：把上面的数据库配置拼成引擎需要的 URL 格式。

        格式：mysql+pymysql://用户名:密码@地址:端口/库名?charset=字符集
        用 @property 是为了像属性一样访问（settings.db_url），而不是当函数调。
        """
        return (
            f"mysql+pymysql://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}?charset=utf8mb4"
        )


# 全局唯一的配置实例：整个项目共用这一个，避免重复读取 .env
settings = Settings()
