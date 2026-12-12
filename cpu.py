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
        self.last_trace= None
        self .trace=[]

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
        if op == 0x4:
            return f"MOVE R{r:X}<-R{s:X}"
        if op == 0x5:
            return f"ADD R{r:X}<-R{s:X}+R{t:X}"
        if op == 0x7:
            return f"OR R{r:X}<-R{s:X}|R{t:X}"
        if op == 0x8:
            return f"AND R{r:X}<-R{s:X}&R{t:X}"
        if op == 0x9:
            return f"XOR R{r:X}<-R{s:X}^{t:X}"
        if op == 0xA:
            return f"ROR R{r:X},{x:X}"
        if op == 0xB:
            return f"JUMP R{r:X}==R0->{xy:02X}"
        if op == 0xC:
            return "HALT"
        return f"OP{op:X} {ir & 0xFFF:03X}"

    def _read_byte(self, addr: int) -> int:
        addr &= 0xFF
        if self.memory is None:
            return 0x00
        if hasattr(self.memory, "read"):
            return self.memory.read(addr) & 0xFF
        return self.memory[addr] & 0xFF
    def _write_byte(self, addr: int, val: int):
        addr &= 0xFF
        val &= 0xFF
        if self.memory is None:
            return
        if hasattr(self.memory, "write"):
            self.memory.write(addr, val)
        else:
            self.memory[addr] = val

    def _write_reg(self, reg: int, val: int):
        self.registers[reg & 0xF] = val & 0xFF

    def _format_reg_change(self, reg: int, old_val: int, overflow: bool = False) -> str:
        reg &= 0xF
        old_val &= 0xFF
        new_val = self.registers[reg] & 0xFF
        if new_val != old_val:
            text = f"R{reg:X}: {old_val:02X}->{new_val:02X}"
        else:
            text = f"R{reg:X} unchanged ({new_val:02X})"
        if overflow:
            text += " OVERFLOW"
        return text

    def step(self) -> bool:
        if self.halted:
            return False

        if self.steps >= self.MAX_STEPS:
            self.halted = True
            self.stop_reason = "STEP LIMIT REACHED"
            self.last_trace = f"STEP {self.steps:03d} | halted ({self.stop_reason})"
            self.trace.append(self.last_trace)
            return False
            
        exec_pc = self.pc & 0xFF
        self.steps += 1
        self.last_overflow = False
        change = "none"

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
            self.stop_reason = "INVALID INSTRUCTION"
            change = f"halted ({self.stop_reason})"
        elif op == 0x4:
            old_val = self.registers[r & 0xF]
            self._write_reg(r, self.registers[s & 0xF])
            change = self._format_reg_change(r, old_val)
        elif op == 0x5:
            old_val = self.registers[r & 0xF]
            a = self.registers[s & 0xF] & 0xFF
            b = self.registers[t & 0xF] & 0xFF
            total = (a + b) & 0xFF
            self.last_overflow = (((a ^ total) & (b ^ total)) & 0x80) != 0
            self._write_reg(r, total)
            change = self._format_reg_change(r, old_val, overflow=self.last_overflow)
        elif op == 0x7:
            old_val = self.registers[r & 0xF]
            self._write_reg(r, self.registers[s & 0xF] | self.registers[t & 0xF])
            change = self._format_reg_change(r, old_val)
        elif op == 0x8:
            old_val = self.registers[r & 0xF]
            self._write_reg(r, self.registers[s & 0xF] & self.registers[t & 0xF])
            change = self._format_reg_change(r, old_val)
        elif op == 0x9:
            old_val = self.registers[r & 0xF]
            self._write_reg(r, self.registers[s & 0xF] ^ self.registers[t & 0xF])
            change = self._format_reg_change(r, old_val)
        elif op == 0xA:
            old_val = self.registers[r & 0xF]
            val = old_val
            shift = x & 0x7
            if shift:
                val = ((val >> shift) | (val << (8 - shift))) & 0xFF
            self._write_reg(r, val)
            change = self._format_reg_change(r, old_val)
        elif op == 0xB:
            if (self.registers[r & 0xF] & 0xFF) == (self.registers[0] & 0xFF):
                old_pc = self.pc
                self.pc = xy & 0xFF
                change = f"PC: {old_pc:02X}->{self.pc:02X}"
            else:
                change = "no jump"
        elif op == 0xC:
            self.halted = True
            self.stop_reason = "HALT"
            change = f"halted ({self.stop_reason})"

        asm = self.disassemble(self.ir)
        self.last_trace = f"#{self.steps:03d} PC={exec_pc:02X} IR={self.ir:04X} {asm} | {change}"
        self.trace.append(self.last_trace)
        return not self.halted