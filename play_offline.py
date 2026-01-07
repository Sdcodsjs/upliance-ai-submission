#!/usr/bin/env python3
"""
Rock-Paper-Scissors-Plus - Offline Mode
Play the game without needing a Google API key!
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
    get_move_emoji,
)
from rps_plus_agent.game_state import reset_game_state, get_game_state


def play_game():
    """Main game loop - plays Rock-Paper-Scissors-Plus offline."""
    print("=" * 50)
    print("🎮 Rock-Paper-Scissors-Plus Game 🎮")
    print("=" * 50)
    print("\nRules:")
    print("  • Best of 3 rounds")
    print("  • Moves: rock (r), paper (p), scissors (s), bomb (b)")
    print("  • Bomb beats everything but can only be used ONCE")
    print("  • Bomb vs bomb = draw")
    print("\nType 'quit' to exit\n")
    print("=" * 50)
    
    state = reset_game_state()
    
    while not state.game_over:
        round_num = state.round_number + 1
        print(f"\n--- Round {round_num} of 3 ---")
        print(f"Score: You {state.user_score} - {state.bot_score} Bot")
        
        if not state.user_bomb_used:
            print("💣 Your bomb is available!")
        
        # Get user move
        while True:
            user_input = input("\nYour move (r/p/s/b): ").strip().lower()
            
            if user_input in ['quit', 'exit', 'q']:
                print("\nThanks for playing! 👋")
                return
            
            move = normalize_move(user_input)
            
            if not is_valid_move(move):
                print(f"❌ Invalid move! Use: rock (r), paper (p), scissors (s), bomb (b)")
                continue
            
            if move == "bomb":
                valid, error = validate_bomb_usage(True, state.user_bomb_used)
                if not valid:
                    print(f"❌ {error}")
                    continue
            
            break
        
        user_move = move
        
        # Get bot move
        bot_move = generate_bot_move(
            bot_bomb_used=state.bot_bomb_used,
            round_number=round_num,
            user_score=state.user_score,
            bot_score=state.bot_score
        )
        
        # Show moves
        user_emoji = get_move_emoji(user_move)
        bot_emoji = get_move_emoji(bot_move)
        print(f"\nYou: {user_emoji} {user_move.upper()}")
        print(f"Bot: {bot_emoji} {bot_move.upper()}")
        
        # Determine winner
        winner, explanation = determine_round_winner(user_move, bot_move)
        
        # Update state
        state.round_number += 1
        if winner == "user":
            state.user_score += 1
            print(f"\n✅ You win this round! {explanation}")
        elif winner == "bot":
            state.bot_score += 1
            print(f"\n❌ Bot wins this round! {explanation}")
        else:
            print(f"\n🤝 Draw! {explanation}")
        
        # Track bomb usage
        if user_move == "bomb":
            state.user_bomb_used = True
        if bot_move == "bomb":
            state.bot_bomb_used = True
        
        # Check if game over
        if state.round_number >= 3:
            state.game_over = True
    
    # Final result
    print("\n" + "=" * 50)
    print("🏆 GAME OVER! 🏆")
    print("=" * 50)
    
    result, message = determine_final_result(state.user_score, state.bot_score)
    
    if result == "user_wins":
        print(f"\n🎉 {message}")
    elif result == "bot_wins":
        print(f"\n😢 {message}")
    else:
        print(f"\n🤝 {message}")
    
    print(f"\nFinal Score: You {state.user_score} - {state.bot_score} Bot")
    print("\nThanks for playing! 👋")


if __name__ == "__main__":
    try:
        play_game()
    except KeyboardInterrupt:
        print("\n\nThanks for playing! 👋")
