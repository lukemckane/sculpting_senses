# Editor-only dev tools for the Claude Code agent (see DEV_PLAN.md §7).
# Registers an MCP toolset "SculptAgentTools" with run_python / run_console.
# Nothing in the runtime experience depends on this file (DEV_PLAN rule 1).

import contextlib
import io
import traceback

import unreal

try:
    import toolset_registry
    from toolset_registry.registration import Registration
except ImportError:  # ToolsetRegistry plugin not loaded: skip silently
    toolset_registry = None


if toolset_registry is not None:

    @unreal.uclass()
    class SculptAgentTools(unreal.ToolsetDefinition):
        """Project dev tools: run editor Python scripts and console commands."""

        @toolset_registry.tool_call
        @staticmethod
        def run_python(code: str) -> str:
            """Runs a Python script in the editor (full `unreal` module).

            Args:
                code: Python source to exec. Use print() to return information.

            Returns:
                Captured stdout (last 20000 chars), plus a traceback if it raised.
            """
            buf = io.StringIO()
            scope = {'unreal': unreal, '__name__': '__sculpt_agent__'}
            try:
                with contextlib.redirect_stdout(buf):
                    exec(compile(code, '<run_python>', 'exec'), scope)  # noqa: S102
            except Exception:  # report errors as text, don't kill the tool
                buf.write('\n' + traceback.format_exc())
            return buf.getvalue()[-20000:]

        @toolset_registry.tool_call
        @staticmethod
        def run_console(command: str) -> str:
            """Runs a console command in the editor world.

            Args:
                command: The console command, e.g. 'stat unit'.

            Returns:
                'ok' once the command was dispatched.
            """
            world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
            unreal.SystemLibrary.execute_console_command(world, command)
            return 'ok'

    _registration = Registration([SculptAgentTools])
    if not _registration.register():
        unreal.log_warning('[Sculpt] SculptAgentTools: toolset registry not available')
    else:
        unreal.log('[Sculpt] SculptAgentTools registered (run_python, run_console)')
