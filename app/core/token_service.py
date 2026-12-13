"""Token 服务：负责生成 JWT 令牌，作为登录后的身份凭证。

JWT（JSON Web Token）是什么：
    一段形如 xxx.yyy.zzz 的字符串，由三部分组成：头部.载荷.签名。
    - 载荷（payload）：放用户信息，比如登录时间、过期时间、用户ID；
    - 签名：用密钥对"头部+载荷"加密生成，防止内容被篡改（造假）。
    服务器不保存登录状态，把信息签进 token 交给客户端，下次请求带回来验签即可。

本模块同时负责两个方向：
    生成（encode）-> create_token
    解析校验（decode）-> parse_token / get_token_user / verify_token / get_token
"""

import json
import time

import jwt  # 库名叫 PyJWT，但导入名是 jwt

from app.core.config import settings


def create_token(login_user: dict) -> str:
    """根据已登录的用户信息生成一个 JWT 字符串。

    参数：
        login_user: 用户信息字典，比如 {"userId": 7, "username": "张三"}
    返回：
        签名后的 JWT 字符串，形如 "eyJhbGciOi..."，前端放到请求头里带回
    """
    # 1. 获取当前时间戳（毫秒）
    # time.time() 是秒级浮点数，乘 1000 转毫秒后取整
    now = int(time.time() * 1000)

    # 2. 计算过期时间：把"分钟"配置换算成毫秒后相加
    # settings.token_expire_time 来自 .env，单位是分钟（当前 300 分钟 = 5 小时）
    expiration_time = now + settings.token_expire_time * 60 * 1000

    # 3. 把时间字段写进用户信息字典（原地修改传入的 dict）
    login_user["loginTime"] = now               # 登录时间：毫秒时间戳
    login_user["expireTime"] = expiration_time   # 过期时间：毫秒时间戳
    # 注意：截图原代码这里误写成 now，会导致登录时间 == 过期时间，token 形同立即过期

    # 4. 准备 JWT 的声明数据（claims，也就是载荷）
    # 把整个用户字典序列化成一个 JSON 字符串塞进 user_key
    # ensure_ascii=False：中文保留"张三"原样，不转成 \u5f20\u4e09
    claims = {"user_key": json.dumps(login_user, ensure_ascii=False)}

    # 5. 构建 JWT 并返回：用密钥签名，防止伪造
    #   claims                 -> 签进 token 的载荷
    #   settings.token_secret  -> 签名密钥，必须是 str/bytes，不能传 settings 对象本身
    #   algorithm="HS256"      -> 签名算法，PyJWT 2.x 起必须显式指定
    return jwt.encode(claims, settings.token_secret, algorithm="HS256")


def parse_token(token: str) -> dict | None:
    """验证 token 真伪，通过则返回里面的用户信息，失败返回 None。

    参数：
        token: 前端从请求头带回来的 JWT 字符串
    返回：
        载荷字典（解析成功）/ None（签名错、过期、格式坏 —— 一律当作未登录）
    """
    try:
        return jwt.decode(token, settings.token_secret, algorithms=["HS256"])
    except jwt.PyJWTError:
        # 签名不符、已过期、格式损坏等所有 JWT 异常，统一视为无效 token
        return None


def get_token_user(token: str) -> dict | None:
    """从 token 中取出完整用户信息（验签 + 反序列化）。

    参数：
        token: JWT 字符串
    返回：
        用户信息字典（含 loginTime/expireTime）/ None（token 无效）
    """
    if not token:
        return None
    # 1. 先验签解析，拿到载荷（签名不对直接得到 None）
    claims = parse_token(token)
    if not claims:
        return None
    # 2. 取出签发时塞进去的 JSON 字符串
    user_json = claims.get("user_key")
    if not user_json:
        return None
    # 3. 反序列化回字典
    return json.loads(user_json)


def verify_token(token: str) -> dict | None:
    """校验 token 是否仍然有效（验签 + 检查过期时间）。

    参数：
        token: JWT 字符串
    返回：
        有效则返回用户信息字典，无效（签名错/已过期）返回 None
    """
    # 注意：这里原代码直接用了 login_user 变量 —— 函数里根本没定义它，
    # 会抛 NameError。正确做法是先从 token 解析出用户信息。
    user = get_token_user(token)
    if not user:
        return None
    # expireTime 是签发时写入的毫秒时间戳，和当前毫秒时间比较
    # 未过期（expireTime >= now）返回用户信息，已过期返回 None
    if user.get("expireTime", 0) >= int(time.time() * 1000):
        return user
    return None


def get_token(authorization: str) -> str | None:
    """从请求头 Authorization 里提取出纯 token 字符串。

    参数：
        authorization: 请求头值，形如 "Bearer eyJhbGciOi..."（也可能直接是 token）
    返回：
        去掉 "Bearer " 前缀的 token 字符串 / None（请求头为空）
    """
    if not authorization:
        return None
    # Bearer 是 OAuth2 的标准前缀，占 7 个字符（含空格），切掉后才是 JWT
    if authorization.startswith("Bearer "):
        return authorization[7:]
    # 前端若直接传了裸 token（没带 Bearer），原样返回即可
    # 注意：原代码这里写成 json.loads(user_json)，user_json 在本函数里不存在，
    # 会抛 NameError；而且 token 是字符串不是 JSON，本就不该反序列化
    return authorization
