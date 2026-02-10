"""
비밀번호 암호화 유틸리티

bcrypt 알고리즘을 사용하여 비밀번호를 안전하게 해싱하고 검증합니다.
"""

from passlib.context import CryptContext

# bcrypt 알고리즘을 사용하는 CryptContext 생성
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """
    비밀번호를 bcrypt로 해싱합니다.

    Args:
        password: 평문 비밀번호

    Returns:
        해싱된 비밀번호 문자열
    """
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    평문 비밀번호와 해싱된 비밀번호를 비교하여 일치 여부를 확인합니다.

    Args:
        plain_password: 평문 비밀번호
        hashed_password: 해싱된 비밀번호

    Returns:
        일치하면 True, 불일치하면 False
    """
    return pwd_context.verify(plain_password, hashed_password)
