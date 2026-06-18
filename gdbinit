set debuginfod enabled on

python

import sys
import os

xdg_config_home=os.getenv("XDG_CONFIG_HOME", os.getenv("HOME") + "/.config")
sys.path.append(xdg_config_home + "/gdb")

import custom

end

set print demangle
set print asm-demangle
set print elements 5
set print characters unlimited
set print static-members off

set breakpoint pending on

set pagination off

# Use the following to print logs into a file (including command output)
# set logging file ~/.local/cache/gdb.log
# set logging enabled on
# set trace-command

tui enable
tui new-layout complete {-horizontal src 2 asm 1} 2 {-horizontal locals 1 args 1 regs 1 } 1 { -horizontal cmd 1 backtrace 1 } 1 status 0
tui layout complete
