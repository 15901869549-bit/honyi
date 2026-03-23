"""
设备认证工具
"""
import secrets
import string


def generate_device_token(sn: str, length: int = 32) -> str:
    """
    生成设备认证令牌

    Args:
        sn: 设备序列号
        length: 令牌长度

    Returns:
        随机令牌字符串
    """
    # 使用 secrets 生成加密安全的随机字符串
    alphabet = string.ascii_letters + string.digits
    random_part = ''.join(secrets.choice(alphabet) for _ in range(length))

    # 添加设备序列号前缀便于识别
    return f"{sn}_{random_part}"


def verify_device_token(sn: str, token: str) -> bool:
    """
    验证设备令牌格式

    Args:
        sn: 设备序列号
        token: 待验证的令牌

    Returns:
        是否有效
    """
    if not token or not sn:
        return False

    # 简单验证：检查前缀
    expected_prefix = f"{sn}_"
    return token.startswith(expected_prefix) and len(token) > len(expected_prefix)
