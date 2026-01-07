#!/usr/bin/env python3
"""
Rock-Paper-Scissors-Plus CLI Interface

A simple CLI wrapper to run the game without the ADK web interface.
This provides an alternative way to interact with the agent.
"""

# Load environment variables from .env file
from dotenv import load_dotenv
load_dotenv()

import asyncio
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from rps_plus_agent.agent import root_agent


async def main():
    """Main function to run the conversational game loop."""
    
    # Create session service and runner
    session_service = InMemorySessionService()
    runner = Runner(
        agent=root_agent,
        app_name="rps_plus_game",
        session_service=session_service
    )
    
    # Create a new session for this game
    session = await session_service.create_session(
        app_name="rps_plus_game",
        user_id="player"
    )
    
    print("=" * 50)
    print("🎮 Rock-Paper-Scissors-Plus Game 🎮")
    print("=" * 50)
    print("Type 'quit' or 'exit' to leave the game.")
    print("Type 'start' or 'play' to begin a new game.")
    print("=" * 50)
    print()
    
    # Initial prompt to start the game
    initial_message = "Hello! I want to play Rock-Paper-Scissors-Plus!"
    
    print(f"You: {initial_message}")
    
    # Get initial response from agent
    content = types.Content(
        role="user",
        parts=[types.Part(text=initial_message)]
    )
    
    async for event in runner.run_async(
        user_id="player",
        session_id=session.id,
        new_message=content
    ):
        if event.is_final_response() and event.content and event.content.parts:
            response_text = event.content.parts[0].text
            print(f"\n🎯 Referee: {response_text}\n")
    
    # Main game loop
    while True:
        try:
            user_input = input("You: ").strip()
            
            if not user_input:
                continue
                
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("\nThanks for playing! Goodbye! 👋")
                break
            
            # Send user input to agent
            content = types.Content(
                role="user",
                parts=[types.Part(text=user_input)]
            )
            
            async for event in runner.run_async(
                user_id="player",
                session_id=session.id,
                new_message=content
            ):
                if event.is_final_response() and event.content and event.content.parts:
                    response_text = event.content.parts[0].text
                    print(f"\n🎯 Referee: {response_text}\n")
                    
        except KeyboardInterrupt:
            print("\n\nThanks for playing! Goodbye! 👋")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}\n")


if __name__ == "__main__":
    asyncio.run(main())
