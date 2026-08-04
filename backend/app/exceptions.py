"""Domain exception hierarchy.

Services raise these. The route layer (or the global exception handler in
app/main.py) translates them into HTTPException responses using the error
envelope documented in docs/API_SPECIFICATION.md §4.

Services must NEVER import HTTPException — that would couple business
rules to FastAPI.
"""


class DeskFlowError(Exception):
    """Base class for all domain errors raised by DeskFlow services."""

    error_code: str = "INTERNAL_ERROR"
    http_status: int = 500


class UnauthorizedError(DeskFlowError):
    """Caller's identity could not be established (missing/expired token)."""

    error_code = "UNAUTHORIZED"
    http_status = 401


class ForbiddenError(DeskFlowError):
    """Caller is authenticated but lacks permission for the action."""

    error_code = "FORBIDDEN"
    http_status = 403


class NotFoundError(DeskFlowError):
    """Requested resource does not exist (or caller may not see it)."""

    error_code = "NOT_FOUND"
    http_status = 404


class ConflictError(DeskFlowError):
    """Duplicate resource or race condition on a unique/atomic operation."""

    error_code = "CONFLICT"
    http_status = 409


class ValidationError(DeskFlowError):
    """Inbound data is structurally invalid for a service rule.

    Most input validation lives at the Pydantic boundary; this is for
    rule-driven validations that need to happen mid-service.
    """

    error_code = "VALIDATION_ERROR"
    http_status = 400


class BusinessRuleViolationError(DeskFlowError):
    """Action violates a documented business rule (e.g., status skip)."""

    error_code = "BUSINESS_RULE_VIOLATION"
    http_status = 422
