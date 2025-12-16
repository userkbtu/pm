from app.models import Decision, PriceTick
from app.state import SystemState
from services.decision_service import DecisionService


class DecisionMaker:
    def __init__(self, state: SystemState, window: int = 15, band: float = 0.0025, model_symbol: str = "AAPL"):
        self.state = state
        self.service = DecisionService(state, window=window, band=band, model_symbol=model_symbol)

    def decide(self, tick: PriceTick) -> Decision:
        return self.service.decide(tick)
