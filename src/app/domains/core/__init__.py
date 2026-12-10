"""Core domain: building blocks shared by every other domain."""

from app.domains.core.entity import Entity, ValueObject
from app.domains.core.errors import ConflictError, DomainError, NotFoundError

__all__ = ["ConflictError", "DomainError", "Entity", "NotFoundError", "ValueObject"]
