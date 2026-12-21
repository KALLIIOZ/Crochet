from passlib.context import CryptContext

pwdContext = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verifyPassword(password: str, hashedPassword: str) -> bool:
    return pwdContext.verify(password, hashedPassword)

def getPasswordhash(password: str) -> str:
    return pwdContext.hash(password)