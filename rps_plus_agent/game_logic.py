"""
Game logic for RPS-Plus.

All the pure functions that handle game rules - no state, no agent stuff.
Easy to test and debug.
"""

from typing import Dict, Any, Tuple, Optional
import random


VALID_MOVES = {"rock", "paper", "scissors", "bomb"}

# shortcuts and common variations
MOVE_ALIASES = {
    "r": "rock",
    "p": "paper",
    "s": "scissors",
    "b": "bomb",
    "stone": "rock",
    "dynamite": "bomb",
    "💣": "bomb",
    "🪨": "rock",
    "📄": "paper",
    "✂️": "scissors",
    "✂": "scissors",
}

# standard RPS: what beats what
BEATS = {
    "rock": "scissors",
    "paper": "rock",
    "scissors": "paper"
}

# for potential future use - what counters each move
COUNTERED_BY = {
    "rock": "paper",
    "paper": "scissors",
    "scissors": "rock"
}


def normalize_move(raw_input: str) -> str:
    """Clean up user input and handle shortcuts like 'r' for rock."""
    if not raw_input:
        return ""
    
    normalized = raw_input.strip().lower()
    
    if normalized in MOVE_ALIASES:
        return MOVE_ALIASES[normalized]
    
    return normalized


def is_valid_move(move: str) -> bool:
    """Check if move is one of: rock, paper, scissors, bomb"""
    return move in VALID_MOVES


def validate_bomb_usage(is_bomb: bool, bomb_already_used: bool) -> Tuple[bool, str]:
    """Make sure player hasn't already used their bomb."""
    if is_bomb and bomb_already_used:
        return False, "Bomb already used! You can only use bomb once per game."
    return True, ""


def determine_round_winner(user_move: str, bot_move: str) -> Tuple[str, str]:
    """
    Figure out who won the round.
    Returns (winner, explanation) where winner is "user", "bot", or "draw"
    """
    # bomb vs bomb
    if user_move == "bomb" and bot_move == "bomb":
        return "draw", "Both played bomb! It's a draw."
    
    # bomb beats everything
    if user_move == "bomb":
        return "user", f"Your bomb destroys {bot_move}! You win this round!"
    
    if bot_move == "bomb":
        return "bot", f"Bot's bomb destroys {user_move}! Bot wins this round!"
    
    # standard RPS
    if user_move == bot_move:
        return "draw", f"Both played {user_move}! It's a draw."
    
    if BEATS.get(user_move) == bot_move:
        return "user", f"{user_move.capitalize()} beats {bot_move}! You win this round!"
    
    return "bot", f"{bot_move.capitalize()} beats {user_move}! Bot wins this round!"


def generate_bot_move(
    bot_bomb_used: bool,
    round_number: int = 1,
    user_score: int = 0,
    bot_score: int = 0
) -> str:
    """
    Pick a move for the bot.
    
    Has some simple strategy:
    - more likely to bomb when losing
    - even more likely in round 3 if behind
    """
    available_moves = ["rock", "paper", "scissors"]
    
    if not bot_bomb_used:
        bomb_chance = 0.15  # base 15%
        
        if user_score > bot_score:
            bomb_chance += 0.15  # behind? bomb more
        
        if round_number == 3 and user_score > bot_score:
            bomb_chance += 0.20  # last round and losing? really bomb
        
        if random.random() < bomb_chance:
            return "bomb"
    
    return random.choice(available_moves)


def determine_final_result(user_score: int, bot_score: int) -> Tuple[str, str]:
    """Get the final game result after 3 rounds."""
    if user_score > bot_score:
        return "user_wins", f"You win the game {user_score}-{bot_score}!"
    elif bot_score > user_score:
        return "bot_wins", f"Bot wins the game {bot_score}-{user_score}. Better luck next time!"
    else:
        return "draw", f"It's a tie! Final score: {user_score}-{bot_score}"


def check_early_win(user_score: int, bot_score: int, rounds_played: int) -> Optional[str]:
    """Check if someone already won (first to 2)."""
    if user_score >= 2:
        return "user"
    if bot_score >= 2:
        return "bot"
    return None


def get_move_emoji(move: str) -> str:
    """Get emoji for a move."""
    emojis = {
        "rock": "🪨",
        "paper": "📄",
        "scissors": "✂️",
        "bomb": "💣"
    }
    return emojis.get(move, "❓")
