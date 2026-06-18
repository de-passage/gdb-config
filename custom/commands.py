import gdb

class AdvCmd(gdb.Command):
    def __init__(self):
        super().__init__("to", gdb.COMMAND_RUNNING)

    def invoke(self, arg, from_tty):
        frame = gdb.selected_frame()
        pc = frame.pc()
        func = frame.function()
        start = int(func.value().address)
        current_offset = pc - start
        offset = int(arg)
        end = gdb.block_for_pc(start).end
        target = start + offset - current_offset
        print(f"Pc: {hex(pc)}\tstart: {hex(start)}\tend: {hex(end)}\ttarget: {hex(target)}")

        if offset <= current_offset:
            raise RuntimeError("Invalid offset")
        if target > end:
            raise RuntimeError("Cannot go outside of block")

        cmd= f"advance *{hex(target)}"
        print(f"Command: {cmd}")
        gdb.execute(cmd)

AdvCmd()

class OffsetCmd(gdb.Command):
    def __init__(self):
        super().__init__("current-offset", gdb.COMMAND_DATA)
    def invoke(self, args, from_tty):
        frame = gdb.selected_frame()
        pc = frame.pc()
        func = frame.function()
        start = int(func.value().address)
        current_offset = pc - start
        print(f"Program counter: {hex(pc)}")
        print(f"Block Start:     {hex(start)}")
        print(f"Current offset:  {current_offset}")
OffsetCmd()

class BlockStartCmd(gdb.Command):
    def __init__(self):
        super().__init__("block-start", gdb.COMMAND_DATA)
    def invoke(self, args, from_tty):
        frame = gdb.selected_frame()
        func = frame.function()
        start = func.value().address
        print(gdb.format_address(start))
BlockStartCmd()
