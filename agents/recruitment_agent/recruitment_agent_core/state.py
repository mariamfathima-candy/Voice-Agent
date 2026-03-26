from enum import Enum, auto


class AgentState(Enum):
    INIT = auto()
    LOAD_APPLICATIONS = auto()
    SELECT_CANDIDATE = auto()
    START_SESSION = auto()
    DIAL = auto()
    DETECT_VOICE = auto()

    GREETING = auto()
    IDENTITY_VERIFICATION = auto()

    WRONG_PERSON = auto()
    ASK_FOR_CANDIDATE = auto()

    CONTEXT_SETTING = auto()
    AVAILABILITY = auto()

    RESCHEDULE = auto()
    CONFIRM_RESCHEDULE = auto()

    ROLE_BRIEFING = auto()
    ROLE_INTEREST_CONFIRMATION = auto()
    EMPLOYMENT_STATUS = auto()
 
    CURRENT_COMPANY = auto()
    CURRENT_ROLE = auto()


    TOTAL_EXPERIENCE = auto()
    RELEVANT_EXPERIENCE = auto()
    RELEVANT_JUSTIFICATION = auto()

    TECH_STACK_USED = auto()
    TECH_STACK_RATING = auto()

    NOTICE_PERIOD = auto()
    CURRENT_CTC = auto()
    EXPECTED_CTC = auto()

    WITHDRAW = auto()
    END = auto()
