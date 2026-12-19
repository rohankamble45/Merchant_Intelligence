from dataclasses import dataclass


@dataclass
class ApiProblem(Exception):
    status_code: int
    code: str
    message: str
    field: str | None = None
    issue: str | None = None
    retryable: bool = False
