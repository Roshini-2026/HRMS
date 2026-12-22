
from pymongo.errors import DuplicateKeyError

from app.models.company import Company
from app.schemas.company import CompanyCreate


async def create_company(data: CompanyCreate) -> Company:
    company = Company(
        name=data.name,
        slug=data.slug
    )

    try:
        await company.insert()
    except DuplicateKeyError:
        raise ValueError("Company slug already exists")

    return company
