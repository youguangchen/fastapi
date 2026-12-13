"""统一响应格式：规定所有接口都返回 {code, msg, data} 结构。

前端只要判断 code 就知道成功失败，不用每个接口各写一套格式。
    - code：业务状态码（200=成功，500=失败）——注意它和业务有关，和 HTTP 状态码是两回事
    - msg：给前端看的提示文字
    - data：真正的数据，成功时有，失败时没有
"""


def ajax_success(msg: str = "操作成功", data=None, **extra) -> dict:
    """构造成功响应。

    参数：
        msg:   提示文字，默认"操作成功"
        data:  数据对象；为 None 时响应里不出现 data 字段
        extra: 额外的顶层字段（比如登录接口要额外返回 token）

    返回：{"code": 200, "msg": ..., "data": ...}
    """
    result = {"code": 200, "msg": msg}

    # 只有数据不为空时，才把 data 放进响应（避免返回 null）
    if data is not None:
        result["data"] = data

    # 把额外字段平铺到顶层，比如 token、imgUrl 直接和 code/msg 并列
    result.update(extra)
    return result


def ajax_error(msg: str = "操作失败", code: int = 500) -> dict:
    """构造失败响应：只返回 code 和 msg，不带 data。"""
    return {"code": code, "msg": msg}


def to_ajax(rows: int) -> dict:
    """根据数据库影响行数决定返回成功还是失败。

    常用于增删改：rows > 0 表示操作成功影响了记录，否则算失败。
    """
    return ajax_success() if rows > 0 else ajax_error()
