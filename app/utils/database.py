from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession


async def commit_with_handling(session: AsyncSession) -> None:
    try:
        await session.commit()
    except IntegrityError as err:
        await session.rollback()
        print("IntegrityError: ", err)
        raise HTTPException(
            status_code=400,
            detail="Integrity Error"
        ) from err
    except SQLAlchemyError as err:
        await session.rollback()
        print("SQLAlchemyError: ", err)
        raise HTTPException(
            status_code=500,
            detail="Database operation failed"
        ) from err