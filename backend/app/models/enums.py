"""Enumerated string values stored in the database.

Values are stored as short strings (not native database enums) so the same
schema works on SQLite and PostgreSQL. Python ``StrEnum`` constants keep the
values centralized; columns are validated by the services that write them.
"""

from enum import StrEnum


class ScanStatus(StrEnum):
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class ScanMode(StrEnum):
    PASSIVE = "passive"
    ACTIVE = "active"


class PageType(StrEnum):
    GENERAL = "general"
    LOGIN = "login"
    REGISTER = "register"
    FORGOT_PASSWORD = "forgot_password"
    RESET_PASSWORD = "reset_password"
    ACCOUNT = "account"
    AUTH_ENDPOINT = "auth_endpoint"
    SENSITIVE = "sensitive"


class Severity(StrEnum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFORMATIONAL = "informational"


class Confidence(StrEnum):
    CONFIRMED = "confirmed"
    SUSPECTED = "suspected"
    INFORMATIONAL = "informational"
    FALSE_POSITIVE = "false_positive"


class DetectionSource(StrEnum):
    NATIVE = "native"
    ZAP = "zap"
    COMBINED = "combined"


class EventLevel(StrEnum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
