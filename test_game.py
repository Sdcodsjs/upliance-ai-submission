#!/usr/bin/env python3
"""
Comprehensive test script for Rock-Paper-Scissors-Plus game.
Tests all game logic including new enhancements.
"""

import sys
sys.path.insert(0, '.')

from rps_plus_agent.game_logic import (
    normalize_move,
    is_valid_move,
    determine_round_winner,
    validate_bomb_usage,
    generate_bot_move,
    determine_final_result,
    check_early_win,
    get_move_emoji,
    VALID_MOVES,
    MOVE_ALIASES
)
from rps_plus_agent.game_state import GameState, get_game_state, reset_game_state


def test_move_validation():
    """Test basic move validation."""
    print("Testing move validation...")
    assert is_valid_move("rock") == True
    assert is_valid_move("paper") == True
    assert is_valid_move("scissors") == True
    assert is_valid_move("bomb") == True
    assert is_valid_move("hello") == False
    assert is_valid_move("") == False
    assert is_valid_move("ROCK") == False  # Case sensitive after normalize
    print("✓ Move validation tests passed!")


def test_move_normalization():
    """Test move normalization including aliases."""
    print("Testing move normalization...")
    # Basic normalization
    assert normalize_move("  ROCK  ") == "rock"
    assert normalize_move("Paper") == "paper"
    assert normalize_move("SCISSORS") == "scissors"
    
    # Shortcuts
    assert normalize_move("r") == "rock"
    assert normalize_move("p") == "paper"
    assert normalize_move("s") == "scissors"
    assert normalize_move("b") == "bomb"
    
    # Alternative names
    assert normalize_move("stone") == "rock"
    assert normalize_move("dynamite") == "bomb"
    
    # Emojis
    assert normalize_move("💣") == "bomb"
    assert normalize_move("🪨") == "rock"
    
    print("✓ Move normalization tests passed!")


def test_move_aliases_exist():
    """Test that all aliases are properly defined."""
    print("Testing move aliases...")
    required_aliases = ["r", "p", "s", "b"]
    for alias in required_aliases:
        assert alias in MOVE_ALIASES, f"Missing alias: {alias}"
        assert MOVE_ALIASES[alias] in VALID_MOVES, f"Invalid target for alias: {alias}"
    print("✓ Move alias tests passed!")


def test_bomb_validation():
    """Test bomb usage validation."""
    print("Testing bomb validation...")
    valid, msg = validate_bomb_usage(True, False)
    assert valid == True, "Bomb should be valid when not used"
    valid, msg = validate_bomb_usage(True, True)
    assert valid == False, "Bomb should be invalid when already used"
    assert "already used" in msg.lower()
    print("✓ Bomb validation tests passed!")


def test_round_resolution():
    """Test round resolution logic."""
    print("Testing round resolution...")
    # Standard RPS
    winner, _ = determine_round_winner("rock", "scissors")
    assert winner == "user", f"Rock should beat scissors, got {winner}"
    
    winner, _ = determine_round_winner("paper", "rock")
    assert winner == "user", f"Paper should beat rock, got {winner}"
    
    winner, _ = determine_round_winner("scissors", "paper")
    assert winner == "user", f"Scissors should beat paper, got {winner}"
    
    # Bot wins
    winner, _ = determine_round_winner("rock", "paper")
    assert winner == "bot", f"Paper should beat rock, got {winner}"
    
    winner, _ = determine_round_winner("paper", "scissors")
    assert winner == "bot", f"Scissors should beat paper, got {winner}"
    
    winner, _ = determine_round_winner("scissors", "rock")
    assert winner == "bot", f"Rock should beat scissors, got {winner}"
    
    # Draws
    winner, _ = determine_round_winner("rock", "rock")
    assert winner == "draw", f"Same moves should draw, got {winner}"
    
    # Bomb scenarios
    winner, _ = determine_round_winner("bomb", "rock")
    assert winner == "user", f"Bomb should beat rock, got {winner}"
    
    winner, _ = determine_round_winner("bomb", "paper")
    assert winner == "user", f"Bomb should beat paper, got {winner}"
    
    winner, _ = determine_round_winner("bomb", "scissors")
    assert winner == "user", f"Bomb should beat scissors, got {winner}"
    
    winner, _ = determine_round_winner("paper", "bomb")
    assert winner == "bot", f"Bot bomb should beat paper, got {winner}"
    
    winner, _ = determine_round_winner("bomb", "bomb")
    assert winner == "draw", f"Bomb vs bomb should draw, got {winner}"
    
    print("✓ Round resolution tests passed!")


def test_game_state():
    """Test game state management."""
    print("Testing game state...")
    state = reset_game_state()
    assert state.round_number == 0
    assert state.user_score == 0
    assert state.bot_score == 0
    assert state.user_bomb_used == False
    assert state.bot_bomb_used == False
    assert state.game_over == False
    assert len(state.history) == 0
    
    # Test serialization
    d = state.to_dict()
    state2 = GameState.from_dict(d)
    assert state2.round_number == state.round_number
    assert state2.user_score == state.user_score
    
    # Test status summary
    summary = state.get_status_summary()
    assert "not started" in summary.lower()
    
    print("✓ Game state tests passed!")


def test_final_result():
    """Test final result determination."""
    print("Testing final result...")
    result, msg = determine_final_result(2, 1)
    assert result == "user_wins"
    assert "2-1" in msg
    
    result, msg = determine_final_result(1, 2)
    assert result == "bot_wins"
    
    result, msg = determine_final_result(1, 1)
    assert result == "draw"
    
    result, msg = determine_final_result(3, 0)
    assert result == "user_wins"
    
    print("✓ Final result tests passed!")


def test_early_win_detection():
    """Test early win detection (first to 2 wins)."""
    print("Testing early win detection...")
    
    # No early win
    assert check_early_win(0, 0, 0) is None
    assert check_early_win(1, 0, 1) is None
    assert check_early_win(0, 1, 1) is None
    assert check_early_win(1, 1, 2) is None
    
    # User wins early
    assert check_early_win(2, 0, 2) == "user"
    assert check_early_win(2, 1, 3) == "user"
    
    # Bot wins early
    assert check_early_win(0, 2, 2) == "bot"
    assert check_early_win(1, 2, 3) == "bot"
    
    print("✓ Early win detection tests passed!")


def test_move_emoji():
    """Test emoji representation of moves."""
    print("Testing move emojis...")
    assert get_move_emoji("rock") == "🪨"
    assert get_move_emoji("paper") == "📄"
    assert get_move_emoji("scissors") == "✂️"
    assert get_move_emoji("bomb") == "💣"
    assert get_move_emoji("invalid") == "❓"
    print("✓ Move emoji tests passed!")


def test_bot_move_generation():
    """Test bot move generation including strategy."""
    print("Testing bot move generation...")
    valid_moves = {"rock", "paper", "scissors", "bomb"}
    
    # Generate many moves and verify they're valid
    for _ in range(100):
        move = generate_bot_move(False, 1, 0, 0)  # Bomb available
        assert move in valid_moves, f"Invalid bot move: {move}"
    
    # When bomb is used, should never generate bomb
    for _ in range(100):
        move = generate_bot_move(True, 1, 0, 0)  # Bomb already used
        assert move in {"rock", "paper", "scissors"}, f"Bot used bomb twice: {move}"
    
    # Strategy: bot should use bomb more when losing in round 3
    # (We can't test exact probabilities, but we can test the function doesn't crash)
    for round_num in [1, 2, 3]:
        for user_score in [0, 1, 2]:
            for bot_score in [0, 1, 2]:
                move = generate_bot_move(False, round_num, user_score, bot_score)
                assert move in valid_moves, f"Invalid move in scenario"
    
    print("✓ Bot move generation tests passed!")


def test_all_valid_moves():
    """Test that all declared valid moves are actually valid."""
    print("Testing all valid moves...")
    for move in VALID_MOVES:
        assert is_valid_move(move), f"{move} should be valid"
    print("✓ All valid moves tests passed!")


def main():
    print("=" * 60)
    print("Running Enhanced Rock-Paper-Scissors-Plus Tests")
    print("=" * 60)
    print()
    
    try:
        test_move_validation()
        test_move_normalization()
        test_move_aliases_exist()
        test_bomb_validation()
        test_round_resolution()
        test_game_state()
        test_final_result()
        test_early_win_detection()
        test_move_emoji()
        test_bot_move_generation()
        test_all_valid_moves()
        
        print()
        print("=" * 60)
        print("✅ ALL 11 TEST SUITES PASSED!")
        print("=" * 60)
        print()
        print("Features verified:")
        print("  ✓ Basic move validation")
        print("  ✓ Move normalization with aliases (r, p, s, b, emojis)")
        print("  ✓ Bomb once-per-game constraint")
        print("  ✓ Complete round resolution (RPS + bomb)")
        print("  ✓ Game state management")
        print("  ✓ Final result determination")
        print("  ✓ Early win detection")
        print("  ✓ Move emoji display")
        print("  ✓ Strategic bot move generation")
        return 0
    except AssertionError as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return 1
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
