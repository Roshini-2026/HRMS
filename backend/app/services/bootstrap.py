from app.core.config import settings
from app.core.security import hash_password
from app.models.user import User, UserRole


async def create_bootstrap_admin():
    email = settings.bootstrap_admin_email.strip().lower()
    existing = await User.find_one(User.email == email)
    if existing:
        return
    admin = User(
        name=settings.bootstrap_admin_name,
        email=email,
        hashed_password=hash_password(settings.bootstrap_admin_password),
        role=UserRole.SUPER_ADMIN,
        company_id=None,
    )
    await admin.insert()
