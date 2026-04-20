from __future__ import annotations


class FatalError(RuntimeError):
    pass


class InvalidRegexError(FatalError):
    def __init__(self, pattern: str, original_error: Exception, context: str = ''):
        self.pattern = pattern
        self.original_error = original_error
        self.context = context
        msg = f"Invalid regex pattern {pattern!r}"
        if context:
            msg += f" ({context})"
        msg += f": {original_error}"
        super().__init__(msg)
