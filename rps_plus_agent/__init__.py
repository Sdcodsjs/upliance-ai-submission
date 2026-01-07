# Rock-Paper-Scissors-Plus Agent Package
# Import agent only when google-adk is available
try:
    from . import agent
except ImportError:
    pass  # Allow package to work without google-adk for testing
