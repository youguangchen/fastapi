"""用户 Schema：Pydantic 层，规定用户数据在 API 里"长什么样"。

和 models/user.py 的区别：
    - models（ORM）：负责数据库表结构，字段叫 username、user_id
    - schemas（Pydantic）：负责接口进出的数据格式，对外暴露驼峰名 userName、userId

关键配置：
    - from_attributes=True：允许从 ORM 对象直接读属性生成 Schema
      （UserSchema.model_validate(user_obj)）
    - populate_by_name=True：字段名和别名两种写法都能传值

注意：字段名必须和 ORM 属性名一致（username），否则 from_attributes 取不到值；
对外展示的名字通过 alias 指定（userName），这样内部外部命名互不干扰。
"""

from datetime import datetime

from pydantic import BaseModel, Field, field_serializer


class UserSchema(BaseModel):
    """用户信息的响应模型：把 ORM 用户对象转成前端要的 JSON 格式。"""

    model_config = {"populate_by_name": True, "from_attributes": True}

    # 用户ID：内部字段 user_id，对外输出别名 userId
    user_id: int | None = Field(default=None, alias="userId")

    # 用户名：字段名必须是 username（和 ORM 一致），对外输出别名 userName
    # 原名 user_name 取不到 ORM 的 username 属性，会得到 None
    username: str | None = Field(default=None, alias="userName")

    # 性别、头像：字段名与 ORM 一致，无需别名
    sex: int | None = None
    avatar: str | None = None

    # 密码：这里保留字段是为了数据传输完整；实际对外返回时通常应剔除
    password: str | None = None

    # 创建时间：内部 create_time，对外输出别名 createTime
    create_time: datetime | None = Field(default=None, alias="createTime")

    @field_serializer("create_time")
    def serialize_time(self, value: datetime | None) -> str | None:
        """时间格式化：返回给前端时统一显示为 xxxx-xx-xx xx:xx:xx 字符串。

        datetime 对象不能直接进 JSON，序列化成字符串更友好。
        """
        if value is None:
            return None
        return value.strftime("%Y-%m-%d %H:%M:%S")
