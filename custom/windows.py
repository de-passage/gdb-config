from .scrollable_window import ScrollableWindow
import itertools
import gdb

class BacktraceWindow(ScrollableWindow):
    name = "backtrace"
    title = "Backtrace"
    gdb_command = "backtrace"

class ThreadsWindow(ScrollableWindow):
    name = "threads"
    title = "Threads"
    gdb_command = "info threads"

def _colorize_args(line):
    if line.startswith('this'):
        frame = gdb.selected_frame()
        this_value = frame.read_var('this').dereference().format_string()
        return f"\033[35mthis = \033[m{this_value}"
    else:
        idx = line.find('=')
        if idx > 0:
            return f"\033[33m{line[:idx+1]}\033[m{line[idx+1:]}"
        else:
            return f"\033[33m{line}\033[m"

def _process_raw_input(line):
    line = _colorize_args(line)
    return line.splitlines()

def _remove_garbage(line):
    if line.startswith("__PRETTY_FUNCTION__"):
        return None
    return line

class ArgsWindow(ScrollableWindow):
    name = "args"
    title = "Args"

    def get_lines(self):
        lines = gdb.execute("info args", to_string=True).splitlines()
        return list(map(_process_raw_input, lines))

class LocalsWindow(ScrollableWindow):
    name = "locals"
    title = "Locals"
    def get_lines(self):
        lines = gdb.execute("info locals", to_string=True).splitlines()
        return list(map(_process_raw_input, filter(_remove_garbage, lines)))

class BreakpointWindow(ScrollableWindow):
    name="breakpoints"
    title="Breakpoints"
    gdb_command="info breakpoints"


