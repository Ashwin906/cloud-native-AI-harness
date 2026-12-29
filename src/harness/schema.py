from enum import StrEnum, auto

class RunStatus(StrEnum):
    PENDING = auto()
    RUNNING = auto()
    FAILED = auto()
    BUDGET_EXCEEDED = auto()
    PAUSED_FOR_APPROVAL = auto()
    COMPLETED = auto()

class StepType(StrEnum):
    USER_PROMPT = auto()
    TOOL_CALL = auto()
    TOOL_RESULT = auto()
    POLICY_BLOCK = auto()
    LLM_RESPONSE = auto()
    FINAL_RESPONSE = auto()

class ApprovalStatus(StrEnum):
    APPROVED = auto()
    REJECTED = auto()
    PENDING = auto()

