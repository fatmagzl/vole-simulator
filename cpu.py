from float8 import add_float8


class CPU:
    MAX_STEPS = 1000

    def __init__(self, memory=None, start_pc=0x00):
        self.memory = memory
        self.registers = [0x00] * 16
        self.pc = start_pc & 0xFF
        self.ir = 0x0000
        self.steps = 0
        self.halted = False
        self.stop_reason = None
        self.last_overflow = False
        self.halt_pc = None
        self.last_pc = None
        self.last_change = ""

    def decode(self, ir: int) -> dict:
        return {
            "opcode": (ir >> 12) & 0xF,
            "r": (ir >> 8) & 0xF,
            "s": (ir >> 4) & 0xF,
            "t": ir & 0xF,
            "xy": ir & 0xFF,
            "x": ir & 0xF,
        }

    def disassemble(self, ir: int) -> str:
        d = self.decode(ir)
        op, r, s, t, xy, x = d["opcode"], d["r"], d["s"], d["t"], d["xy"], d["x"]
        if op == 0x0:
            return "INVALID INSTRUCTION"
        if op == 0x1:
            return f"LOAD R{r:X} <- [{xy:02X}]"
        if op == 0x2:
            return f"LOAD R{r:X} <- {xy:02X}"
        if op == 0x3:
            return f"STORE [{xy:02X}] <- R{r:X}"
        if op == 0x4:
            return f"MOVE R{t:X} <- R{s:X}"
        if op == 0x5:
            return f"ADD R{r:X} <- R{s:X} + R{t:X}"
        if op == 0x6:
            return f"FADD R{r:X} <- R{s:X} + R{t:X}"
        if op == 0x7:
            return f"OR R{r:X} <- R{s:X} | R{t:X}"
        if op == 0x8:
            return f"AND R{r:X} <- R{s:X} & R{t:X}"
        if op == 0x9:
            return f"XOR R{r:X} <- R{s:X} ^ R{t:X}"
        if op == 0xA:
            return f"ROR R{r:X}, {x:X}"
        if op == 0xB:
            return f"JUMP R{r:X} == R0 -> {xy:02X}"
        if op == 0xC:
            return "HALT"
        if op == 0xD:
            return f"LOAD R{r:X} <- [R{s:X}]"
        if op == 0xE:
            return f"STORE [R{s:X}] <- R{r:X}"
        return f"PRINT R{r:X}, {x:X}"

    def format_trace(self) -> str:
        pc_str = f"{self.last_pc:02X}" if self.last_pc is not None else "--"
        asm = self.disassemble(self.ir)
        return f"Step {self.steps:04d} | PC={pc_str} | IR={self.ir:04X} | {asm:<22} | {self.last_change}"

    def _read_byte(self, addr: int) -> int:
        addr &= 0xFF
        if self.memory is None:
            return 0x00
        if hasattr(self.memory, "read"):
            return self.memory.read(addr) & 0xFF
        return self.memory[addr] & 0xFF

    def _write_reg(self, reg: int, val: int):
        self.registers[reg & 0xF] = val & 0xFF

    def step(self) -> bool:
        if self.halted:
            return False

        if self.steps >= self.MAX_STEPS:
            self.halted = True
            self.halt_pc = self.pc & 0xFF
            self.stop_reason = "STEP LIMIT REACHED"
            self.last_change = "STEP LIMIT REACHED"
            return False

        self.steps += 1
        self.last_overflow = False
        self.last_change = ""
        self.last_pc = self.pc & 0xFF

        # 1. Fetch (2 baytlık komut, 1 baytlık döngüsel PC)
        high = self._read_byte(self.pc)
        low = self._read_byte((self.pc + 1) & 0xFF)
        self.ir = ((high << 8) | low) & 0xFFFF
        self.pc = (self.pc + 2) & 0xFF

        # 2. Decode
        d = self.decode(self.ir)
        op, r, s, t, xy, x = d["opcode"], d["r"], d["s"], d["t"], d["xy"], d["x"]

        # 3. Execute
        if op == 0x0:
            self.halted = True
            self.halt_pc = self.last_pc
            self.stop_reason = "INVALID INSTRUCTION"
            self.last_change = f"INVALID INSTRUCTION at PC={self.last_pc:02X}"
            return False
        elif op == 0x2:
            dst = r & 0xF
            self._write_reg(dst, xy)
            self.last_change = f"R{dst:X} <- {self.registers[dst]:02X}"
        elif op == 0x4:
            dst = t & 0xF
            self._write_reg(dst, self.registers[s])
            self.last_change = f"R{dst:X} <- {self.registers[dst]:02X}"
        elif op == 0x5:
            dst = r & 0xF
            a = self.registers[s] & 0xFF
            b = self.registers[t] & 0xFF
            total = (a + b) & 0xFF
            self.last_overflow = (((a ^ total) & (b ^ total)) & 0x80) != 0
            self._write_reg(dst, total)
            ovf_tag = " OVERFLOW" if self.last_overflow else ""
            self.last_change = f"R{dst:X} <- {self.registers[dst]:02X}{ovf_tag}"
        elif op == 0x6:
            dst = r & 0xF
            bits_s = format(self.registers[s] & 0xFF, "08b")
            bits_t = format(self.registers[t] & 0xFF, "08b")
            try:
                res_bits = add_float8(bits_s, bits_t)
            except OverflowError:
                self.halted = True
                self.halt_pc = self.last_pc
                self.stop_reason = "FLOAT OVERFLOW"
                self.last_change = f"FLOAT OVERFLOW at PC={self.last_pc:02X}"
                return False
            self._write_reg(dst, int(res_bits, 2))
            self.last_change = f"R{dst:X} <- {self.registers[dst]:02X}"
        elif op == 0x7:
            dst = r & 0xF
            self._write_reg(dst, self.registers[s] | self.registers[t])
            self.last_change = f"R{dst:X} <- {self.registers[dst]:02X}"
        elif op == 0x8:
            dst = r & 0xF
            self._write_reg(dst, self.registers[s] & self.registers[t])
            self.last_change = f"R{dst:X} <- {self.registers[dst]:02X}"
        elif op == 0x9:
            dst = r & 0xF
            self._write_reg(dst, self.registers[s] ^ self.registers[t])
            self.last_change = f"R{dst:X} <- {self.registers[dst]:02X}"
        elif op == 0xA:
            dst = r & 0xF
            val = self.registers[dst] & 0xFF
            shift = x & 0x7
            if shift:
                val = ((val >> shift) | (val << (8 - shift))) & 0xFF
            self._write_reg(dst, val)
            self.last_change = f"R{dst:X} <- {self.registers[dst]:02X}"
        elif op == 0xB:
            jumped = (self.registers[r] & 0xFF) == (self.registers[0] & 0xFF)
            if jumped:
                target = xy & 0xFF
                self.pc = target
                self.last_change = f"PC -> {target:02X}"
            else:
                self.last_change = "no jump"
        elif op == 0xC:
            self.halted = True
            self.halt_pc = self.last_pc
            self.stop_reason = "HALT"
            self.last_change = f"HALT at PC={self.last_pc:02X}"
            return False
        else:
            self.last_change = "unhandled in CPU"

        return True