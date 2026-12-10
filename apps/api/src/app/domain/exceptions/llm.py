class LlmError(Exception):
    """Base class for LLM provider failures."""


class LlmUnavailableError(LlmError):
    def __init__(self, detail: str, *, status_code: int | None = None) -> None:
        self.status_code = status_code
        super().__init__(detail)


class LlmTimeoutError(LlmError):
    def __init__(self, detail: str = "LLM request timed out") -> None:
        super().__init__(detail)


class DailyTokenLimitError(LlmError):
    def __init__(self, detail: str = "Daily LLM token limit reached") -> None:
        super().__init__(detail)
