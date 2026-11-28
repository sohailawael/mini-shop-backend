import hashlib


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def register_user(users_store: list[dict], name: str, email: str, password: str, role: str = "customer") -> dict | None:
    normalized_role = role.lower()
    if normalized_role not in {"admin", "customer"}:
        normalized_role = "customer"

    for user in users_store:
        if user["email"].lower() == email.lower():
            return None

    new_id = max([u["id"] for u in users_store], default=0) + 1
    new_user = {
        "id": new_id,
        "name": name,
        "email": email,
        "password": hash_password(password),
        "role": normalized_role,
    }
    users_store.append(new_user)
    return {
        "id": new_user["id"],
        "name": new_user["name"],
        "email": new_user["email"],
        "role": new_user["role"],
    }


def login_user(users_store: list[dict], email: str, password: str) -> dict | None:
    hashed_input = hash_password(password)
    for user in users_store:
        if user["email"].lower() == email.lower() and user["password"] == hashed_input:
            return {
                "id": user["id"],
                "name": user["name"],
                "email": user["email"],
                "role": user["role"],
            }
    return None


def is_admin(users_store: list[dict], user_id: int | None) -> bool:
    if user_id is None:
        return False
    for user in users_store:
        if user["id"] == user_id and user.get("role", "customer").lower() == "admin":
            return True
    return False