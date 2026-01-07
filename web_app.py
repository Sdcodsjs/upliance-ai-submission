#!/usr/bin/env python3
"""
Rock-Paper-Scissors-Plus Web Dashboard
A beautiful web-based game interface running on localhost.
"""

from flask import Flask, render_template, jsonify, request, session
import sys
import os
import secrets

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from rps_plus_agent.game_logic import (
    normalize_move,
    is_valid_move,
    determine_round_winner,
    validate_bomb_usage,
    generate_bot_move,
    determine_final_result,
    get_move_emoji,
)

app = Flask(__name__, template_folder='templates', static_folder='static')
app.secret_key = secrets.token_hex(16)


def get_session_state():
    """Get or initialize game state from session."""
    if 'game_state' not in session:
        session['game_state'] = {
            'round_number': 0,
            'user_score': 0,
            'bot_score': 0,
            'user_bomb_used': False,
            'bot_bomb_used': False,
            'game_over': False,
            'history': []
        }
    return session['game_state']


def save_session_state(state):
    """Save game state to session."""
    session['game_state'] = state
    session.modified = True


@app.route('/')
def index():
    """Render the main game page."""
    return render_template('game.html')


@app.route('/api/status', methods=['GET'])
def get_status():
    """Get current game status."""
    state = get_session_state()
    return jsonify({
        'success': True,
        'state': state,
        'user_bomb_available': not state['user_bomb_used'],
        'bot_bomb_available': not state['bot_bomb_used']
    })


@app.route('/api/new_game', methods=['POST'])
def new_game():
    """Start a new game."""
    state = {
        'round_number': 0,
        'user_score': 0,
        'bot_score': 0,
        'user_bomb_used': False,
        'bot_bomb_used': False,
        'game_over': False,
        'history': []
    }
    save_session_state(state)
    return jsonify({
        'success': True,
        'message': 'New game started!',
        'state': state
    })


@app.route('/api/play', methods=['POST'])
def play_round():
    """Play a round with the given move."""
    state = get_session_state()
    
    if state['game_over']:
        return jsonify({
            'success': False,
            'error': 'Game is over! Start a new game.',
            'state': state
        })
    
    data = request.get_json()
    user_input = data.get('move', '')
    
    # Normalize and validate move
    move = normalize_move(user_input)
    
    if not is_valid_move(move):
        return jsonify({
            'success': False,
            'error': f'Invalid move: {user_input}. Use rock, paper, scissors, or bomb.',
            'state': state
        })
    
    # Check bomb usage
    if move == 'bomb':
        valid, error = validate_bomb_usage(True, state['user_bomb_used'])
        if not valid:
            return jsonify({
                'success': False,
                'error': error,
                'state': state
            })
    
    # Get bot move
    bot_move = generate_bot_move(
        bot_bomb_used=state['bot_bomb_used'],
        round_number=state['round_number'] + 1,
        user_score=state['user_score'],
        bot_score=state['bot_score']
    )
    
    # Determine winner
    winner, explanation = determine_round_winner(move, bot_move)
    
    # Update state
    state['round_number'] += 1
    
    if winner == 'user':
        state['user_score'] += 1
    elif winner == 'bot':
        state['bot_score'] += 1
    
    if move == 'bomb':
        state['user_bomb_used'] = True
    if bot_move == 'bomb':
        state['bot_bomb_used'] = True
    
    # Add to history
    state['history'].append({
        'round': state['round_number'],
        'user_move': move,
        'bot_move': bot_move,
        'user_emoji': get_move_emoji(move),
        'bot_emoji': get_move_emoji(bot_move),
        'winner': winner,
        'explanation': explanation
    })
    
    # Check if game over
    final_result = None
    final_message = None
    if state['round_number'] >= 3:
        state['game_over'] = True
        result_type, final_message = determine_final_result(
            state['user_score'],
            state['bot_score']
        )
        final_result = result_type
    
    save_session_state(state)
    
    return jsonify({
        'success': True,
        'round': state['round_number'],
        'user_move': move,
        'bot_move': bot_move,
        'user_emoji': get_move_emoji(move),
        'bot_emoji': get_move_emoji(bot_move),
        'winner': winner,
        'explanation': explanation,
        'state': state,
        'game_over': state['game_over'],
        'final_result': final_result,
        'final_message': final_message
    })


if __name__ == '__main__':
    print("=" * 50)
    print("🎮 Rock-Paper-Scissors-Plus Web Game 🎮")
    print("=" * 50)
    print("\n🌐 Open your browser at: http://localhost:5000\n")
    print("Press Ctrl+C to stop the server")
    print("=" * 50)
    app.run(debug=True, host='0.0.0.0', port=5000)
