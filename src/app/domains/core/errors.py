"""Domain-level exceptions."""


class DomainError(Exception):
    """Base class for all domain errors (business rule violations)."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class NotFoundError(DomainError):
    """Requested aggregate does not exist."""


class ConflictError(DomainError):
    """Operation conflicts with current state."""
