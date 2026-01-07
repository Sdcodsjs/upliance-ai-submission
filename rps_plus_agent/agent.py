"""
RPS-Plus ADK Agent

The main agent definition with all the tools.
"""

from google.adk.agents import Agent
from typing import Dict, Any, List

from .game_state import get_game_state, reset_game_state, GameState
from .game_logic import (
    normalize_move,
    is_valid_move,
    validate_bomb_usage,
    determine_round_winner,
    generate_bot_move,
    determine_final_result,
    check_early_win,
    get_move_emoji,
    VALID_MOVES,
    MOVE_ALIASES
)


# --- TOOLS ---

def validate_move(user_input: str) -> Dict[str, Any]:
    """
    Check if the user's move is valid.
    Handles shortcuts like 'r' for rock, checks bomb usage, etc.
    """
    state = get_game_state()
    
    if state.game_over:
        return {
            "valid": False,
            "move": "",
            "is_bomb": False,
            "error_message": "Game is already over! Start a new game to play again.",
            "current_state": state.to_dict()
        }
    
    move = normalize_move(user_input)
    
    if not is_valid_move(move):
        return {
            "valid": False,
            "move": "",
            "is_bomb": False,
            "error_message": f"Invalid move '{user_input}'. Valid moves are: rock, paper, scissors, bomb",
            "current_state": state.to_dict()
        }
    
    is_bomb = (move == "bomb")
    if is_bomb:
        bomb_valid, bomb_error = validate_bomb_usage(True, state.user_bomb_used)
        if not bomb_valid:
            return {
                "valid": False,
                "move": "",
                "is_bomb": True,
                "error_message": bomb_error,
                "current_state": state.to_dict()
            }
    
    return {
        "valid": True,
        "move": move,
        "is_bomb": is_bomb,
        "error_message": "",
        "current_state": state.to_dict(),
        "accepted_aliases": list(MOVE_ALIASES.keys())
    }


def resolve_round(user_move: str, bot_move: str) -> Dict[str, Any]:
    """Figure out who won the round."""
    winner, explanation = determine_round_winner(user_move, bot_move)
    
    return {
        "winner": winner,
        "user_move": user_move,
        "bot_move": bot_move,
        "explanation": explanation
    }


def update_game_state(
    user_move: str,
    bot_move: str,
    round_winner: str
) -> Dict[str, Any]:
    """Update state after a round - scores, bomb usage, etc."""
    state = get_game_state()
    
    state.round_number += 1
    
    if round_winner == "user":
        state.user_score += 1
    elif round_winner == "bot":
        state.bot_score += 1
    
    if user_move == "bomb":
        state.user_bomb_used = True
    if bot_move == "bomb":
        state.bot_bomb_used = True
    
    state.history.append({
        "round": state.round_number,
        "user_move": user_move,
        "bot_move": bot_move,
        "winner": round_winner
    })
    
    final_result = ""
    if state.round_number >= 3:
        state.game_over = True
        result_type, final_result = determine_final_result(
            state.user_score, 
            state.bot_score
        )
    
    round_summary = (
        f"Round {state.round_number} complete. "
        f"Score: You {state.user_score} - {state.bot_score} Bot"
    )
    
    return {
        "success": True,
        "new_state": state.to_dict(),
        "round_summary": round_summary,
        "game_over": state.game_over,
        "final_result": final_result
    }


def get_bot_move() -> Dict[str, Any]:
    """Pick a move for the bot. Has some basic strategy."""
    state = get_game_state()
    move = generate_bot_move(
        bot_bomb_used=state.bot_bomb_used,
        round_number=state.round_number + 1,
        user_score=state.user_score,
        bot_score=state.bot_score
    )
    
    return {
        "move": move,
        "move_emoji": get_move_emoji(move),
        "is_bomb": (move == "bomb")
    }


def start_new_game() -> Dict[str, Any]:
    """Reset everything for a new game."""
    state = reset_game_state()
    
    rules = """Welcome to Rock-Paper-Scissors-Plus!

Rules:
- Best of 3 rounds
- Moves: rock, paper, scissors, bomb (or r/p/s/b)
- Bomb beats everything but you can only use it once
- Invalid move = you lose that round

Make your move!"""
    
    return {
        "success": True,
        "state": state.to_dict(),
        "message": rules
    }


def get_current_status() -> Dict[str, Any]:
    """Get current game status."""
    state = get_game_state()
    
    return {
        "round_number": state.round_number,
        "user_score": state.user_score,
        "bot_score": state.bot_score,
        "user_bomb_available": not state.user_bomb_used,
        "bot_bomb_available": not state.bot_bomb_used,
        "game_over": state.game_over,
        "status_message": state.get_status_summary()
    }


def get_game_history() -> Dict[str, Any]:
    """Get history of rounds played."""
    state = get_game_state()
    
    if not state.history:
        return {
            "rounds": [],
            "total_rounds": 0,
            "formatted_history": "No rounds played yet."
        }
    
    lines = []
    for entry in state.history:
        user_emoji = get_move_emoji(entry["user_move"])
        bot_emoji = get_move_emoji(entry["bot_move"])
        winner_text = {
            "user": "You won!",
            "bot": "Bot won!",
            "draw": "Draw"
        }.get(entry["winner"], "Unknown")
        
        lines.append(
            f"Round {entry['round']}: You {user_emoji} vs Bot {bot_emoji} - {winner_text}"
        )
    
    formatted = "\n".join(lines)
    formatted += f"\n\nScore: You {state.user_score} - {state.bot_score} Bot"
    
    return {
        "rounds": state.history,
        "total_rounds": len(state.history),
        "formatted_history": formatted
    }


# --- AGENT ---

SYSTEM_INSTRUCTION = """You're the referee for Rock-Paper-Scissors-Plus.

RULES (keep explanation short):
- Best of 3 rounds
- Moves: rock, paper, scissors, bomb (shortcuts: r, p, s, b)
- Bomb beats everything but can only be used once per game
- Bomb vs bomb = draw
- Invalid move = lost round

HOW TO PLAY:
1. When user wants to play, call start_new_game
2. For each move:
   - validate_move to check input
   - if invalid: tell them, update_game_state with winner="bot"
   - if valid: get_bot_move, resolve_round, update_game_state
3. After each round show: round number, both moves, who won, score
4. After round 3, announce final winner

Keep responses short. Accept shortcuts like 'r' for rock.
Game ends after 3 rounds, no exceptions.
"""

root_agent = Agent(
    name="rps_plus_referee",
    model="gemini-2.0-flash",
    description="RPS-Plus game referee - 3 rounds, bomb power-up",
    instruction=SYSTEM_INSTRUCTION,
    tools=[
        validate_move,
        resolve_round,
        update_game_state,
        get_bot_move,
        start_new_game,
        get_current_status,
        get_game_history
    ],
)
