# test_transitions.py
from agent.state import AgentState
from agent.transitions import next_state

state = AgentState.AVAILABILITY

print(next_state(state, "YES"))             # END
print(next_state(state, "NOT_NOW"))         # RESCHEDULE
print(next_state(state, "NOT_INTERESTED"))  # WITHDRAW
