"""
Core modules for the multi-purpose automation bot.
"""
from .actions import ActionEngine
from .script_runner import ScriptRunner
from .recorder import MacroRecorder

__all__ = ["ActionEngine", "ScriptRunner", "MacroRecorder"]
