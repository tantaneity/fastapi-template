from app.core.exceptions import EmailAlreadyExistsError, UserNotFoundError
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserCreate, UserResponse, UserUpdate


class UserService:
    def __init__(self, repository: UserRepository) -> None:
        self._repository = repository

    async def list_users(self, skip: int, limit: int) -> list[UserResponse]:
        users = await self._repository.list(skip, limit)
        return [UserResponse.model_validate(user) for user in users]

    async def get_user(self, user_id: int) -> UserResponse:
        user = await self._get_entity(user_id)
        return UserResponse.model_validate(user)

    async def create_user(self, data: UserCreate) -> UserResponse:
        if await self._repository.get_by_email(data.email) is not None:
            raise EmailAlreadyExistsError(data.email)
        user = await self._repository.create(data)
        return UserResponse.model_validate(user)

    async def update_user(self, user_id: int, data: UserUpdate) -> UserResponse:
        user = await self._get_entity(user_id)
        if data.email is not None and data.email != user.email:
            if await self._repository.get_by_email(data.email) is not None:
                raise EmailAlreadyExistsError(data.email)
        updated = await self._repository.update(user, data)
        return UserResponse.model_validate(updated)

    async def delete_user(self, user_id: int) -> None:
        user = await self._get_entity(user_id)
        await self._repository.delete(user)

    async def _get_entity(self, user_id: int) -> User:
        user = await self._repository.get(user_id)
        if user is None:
            raise UserNotFoundError(user_id)
        return user
