"""
Game state for RPS-Plus.

Simple dataclass to track the game. Uses a global singleton
so state persists between tool calls.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional


@dataclass
class GameState:
    """Holds all the game state we need to track."""
    round_number: int = 0
    user_score: int = 0
    bot_score: int = 0
    user_bomb_used: bool = False
    bot_bomb_used: bool = False
    game_over: bool = False
    history: List[Dict[str, Any]] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dict for passing around."""
        return {
            "round_number": self.round_number,
            "user_score": self.user_score,
            "bot_score": self.bot_score,
            "user_bomb_used": self.user_bomb_used,
            "bot_bomb_used": self.bot_bomb_used,
            "game_over": self.game_over,
            "history": self.history
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "GameState":
        """Create from dict."""
        return cls(
            round_number=data.get("round_number", 0),
            user_score=data.get("user_score", 0),
            bot_score=data.get("bot_score", 0),
            user_bomb_used=data.get("user_bomb_used", False),
            bot_bomb_used=data.get("bot_bomb_used", False),
            game_over=data.get("game_over", False),
            history=data.get("history", [])
        )
    
    def get_status_summary(self) -> str:
        """Quick status string for display."""
        if self.round_number == 0:
            return "Game not started"
        
        status = f"Round {self.round_number}/3 | Score: You {self.user_score} - {self.bot_score} Bot"
        
        bombs = []
        bombs.append("Your bomb: " + ("used" if self.user_bomb_used else "available"))
        bombs.append("Bot bomb: " + ("used" if self.bot_bomb_used else "available"))
        
        return f"{status} | {' | '.join(bombs)}"


# global state - keeps things simple
_current_game_state: Optional[GameState] = None


def get_game_state() -> GameState:
    """Get current state, create new one if needed."""
    global _current_game_state
    if _current_game_state is None:
        _current_game_state = GameState()
    return _current_game_state


def reset_game_state() -> GameState:
    """Start fresh."""
    global _current_game_state
    _current_game_state = GameState()
    return _current_game_state


def set_game_state(state: GameState) -> None:
    """Set the state directly."""
    global _current_game_state
    _current_game_state = state
