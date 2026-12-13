"""密码安全工具：用 bcrypt 做单向加密和校验。

bcrypt 的三个内置方法：
    - gensalt(rounds)：生成随机盐，rounds 是计算轮数（2^rounds 次迭代），越大越安全但越慢
    - hashpw(password_bytes, salt)：把密码和盐一起算成哈希，盐会拼进结果里
    - checkpw(password_bytes, hashed_bytes)：从哈希串里取出盐重算并比对，只返回 True/False

注意：bcrypt 只接受 bytes，且密码最长 72 字节，超过会抛 ValueError。
"""

import bcrypt

# bcrypt 的密码长度上限（字节）。中文 UTF-8 一个字 3 字节，约 24 个汉字就会触顶
MAX_PASSWORD_BYTES = 72


def encrypt_password(password: str) -> str:
    """注册时用：把明文密码加密成可存库的哈希字符串。

    流程：明文 → bytes → 生成盐 → hashpw 算哈希 → decode 成 str
    每次生成的盐都不同，所以同一个密码每次加密结果都不一样（防彩虹表）。
    """
    # str → bytes：bcrypt 底层是 C 库，只认字节
    password_bytes = password.encode("utf-8")

    # 提前拦截超长密码，给出明确错误，而不是让 bcrypt 自己抛异常
    if len(password_bytes) > MAX_PASSWORD_BYTES:
        raise ValueError("密码不能超过 72 字节（中文约 24 个字）")

    # 生成随机盐，12 轮（约 2^12=4096 次迭代）；数字越大越安全但越慢
    salt = bcrypt.gensalt(12)

    # 算哈希：结果里已经包含了盐，所以数据库只需存这一整串，不用单独存盐
    # bytes → str：转成字符串才能存进数据库的 VARCHAR 字段
    return bcrypt.hashpw(password_bytes, salt).decode("utf-8")


def matches_password(password: str, hashed: str) -> bool:
    """登录时用：校验输入密码和存的哈希是否匹配。

    参数：
        password: 用户这次输入的明文密码
        hashed:   数据库里存的哈希串（注册时 encrypt_password 生成的）

    返回：匹配 True，不匹配 False；哈希串本身损坏时也当作 False（不让接口崩）。
    """
    try:
        # 两个参数都要先转 bytes；checkpw 内部会自动从 hashed 里取出盐
        return bcrypt.checkpw(
            password.encode("utf-8"), hashed.encode("utf-8")
        )
    except ValueError:
        # 哈希串格式非法（如数据库存错、被截断）会抛 ValueError: Invalid salt
        # 这里吞掉异常当作"密码错误"，避免登录接口直接 500
        return False
