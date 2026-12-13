"""系统日志配置：配置项目统一的日志输出方式。

用 loguru 而不是 Python 自带的 logging，是因为它开箱即用、自带彩色输出。
其它模块只需 from app.core.logger import logger，然后 logger.info("...") 即可。
"""

import sys

from loguru import logger

# 先移除 loguru 默认的输出配置，换成我们自定义的格式
logger.remove()

# 添加1：输出到控制台（终端），方便开发时实时看日志
# format 格式：时间 | 级别 | 文件名:行号 | 日志内容
logger.add(
    sys.stdout,
    level="INFO",
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | "
           "<cyan>{name}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
)

# 添加2：同时写入文件，每天一个文件，方便事后排查问题
logger.add(
    "logs/app_{time:YYYY-MM-DD}.log",  # 文件名按日期生成
    level="INFO",
    rotation="00:00",  # 每天 0 点创建新文件
    retention="7 days",  # 日志最多保留 7 天，自动清理更旧的
    encoding="utf-8",  # 用 utf-8 编码，避免中文乱码
)
