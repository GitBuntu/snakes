import os
import secrets


def main():
    fd = os.open(".env", os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as file:
        file.write(f"TENANT_A_API_KEY={secrets.token_urlsafe(32)}\n")
        file.write(f"TENANT_B_API_KEY={secrets.token_urlsafe(32)}\n")


if __name__ == "__main__":
    main()
