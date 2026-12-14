from float8 import add_float8, float8_to_decimal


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
        self.output = []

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
        if op == 0xF:
            mode = x & 0xF
            mode_names = {
                0x0: "HEX",
                0x1: "DEC",
                0x2: "ASCII",
                0x3: "FLOAT8",
            }
            mode_label = mode_names.get(mode, f"INVALID MODE {mode:X}")
            return f"PRINT R{r:X} ({mode_label})"
        return "INVALID INSTRUCTION"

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

    def _write_byte(self, addr: int, val: int):
        a = addr & 0xFF
        v = val & 0xFF
        if self.memory is None:
            return
        if hasattr(self.memory, "write"):
            self.memory.write(a, v)
        else:
            self.memory[a] = v

    def _write_reg(self, reg: int, val: int):
        self.registers[reg & 0xF] = val & 0xFF

    def step(self) -> bool:
        if self.halted:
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
        elif op == 0x1:
            dst = r & 0xF
            val = self._read_byte(xy) & 0xFF
            self._write_reg(dst, val)
            self.last_change = f"R{dst:X} <- {val:02X}"
        elif op == 0x2:
            dst = r & 0xF
            self._write_reg(dst, xy)
            self.last_change = f"R{dst:X} <- {self.registers[dst]:02X}"
        elif op == 0x3:
            val = self.registers[r & 0xF] & 0xFF
            self._write_byte(xy, val)
            self.last_change = f"[{xy:02X}] <- {val:02X}"
        elif op == 0x4:
            dst = t & 0xF
            self._write_reg(dst, self.registers[s & 0xF])
            self.last_change = f"R{dst:X} <- {self.registers[dst]:02X}"
        elif op == 0x5:
            dst = r & 0xF
            a = self.registers[s & 0xF] & 0xFF
            b = self.registers[t & 0xF] & 0xFF
            total = (a + b) & 0xFF
            self.last_overflow = (((a ^ total) & (b ^ total)) & 0x80) != 0
            self._write_reg(dst, total)
            ovf_tag = " OVERFLOW" if self.last_overflow else ""
            self.last_change = f"R{dst:X} <- {self.registers[dst]:02X}{ovf_tag}"
        elif op == 0x6:
            dst = r & 0xF
            bits_s = format(self.registers[s & 0xF] & 0xFF, "08b")
            bits_t = format(self.registers[t & 0xF] & 0xFF, "08b")
            try:
                res_bits = add_float8(bits_s, bits_t)
            except OverflowError:
                self.halted = True
                self.halt_pc = self.last_pc
                self.stop_reason = "FLOAT OVERFLOW"
                self.last_change = f"FLOAT OVERFLOW at PC={self.last_pc:02X}"
            else:
                self._write_reg(dst, int(res_bits, 2))
                self.last_change = f"R{dst:X} <- {self.registers[dst]:02X}"
        elif op == 0x7:
            dst = r & 0xF
            self._write_reg(dst, self.registers[s & 0xF] | self.registers[t & 0xF])
            self.last_change = f"R{dst:X} <- {self.registers[dst]:02X}"
        elif op == 0x8:
            dst = r & 0xF
            self._write_reg(dst, self.registers[s & 0xF] & self.registers[t & 0xF])
            self.last_change = f"R{dst:X} <- {self.registers[dst]:02X}"
        elif op == 0x9:
            dst = r & 0xF
            self._write_reg(dst, self.registers[s & 0xF] ^ self.registers[t & 0xF])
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
            jumped = (self.registers[r & 0xF] & 0xFF) == (self.registers[0] & 0xFF)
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
        elif op == 0xD:
            dst = r & 0xF
            src = s & 0xF
            addr = self.registers[src] & 0xFF
            val = self._read_byte(addr) & 0xFF
            self._write_reg(dst, val)
            self.last_change = f"R{dst:X} <- {val:02X}"
        elif op == 0xE:
            src = s & 0xF
            reg_idx = r & 0xF
            addr = self.registers[src] & 0xFF
            val = self.registers[reg_idx] & 0xFF
            self._write_byte(addr, val)
            self.last_change = f"[{addr:02X}] <- {val:02X}"
        elif op == 0xF:
            dst = r & 0xF
            mode = x & 0xF
            val = self.registers[dst] & 0xFF
            if mode == 0x0:
                out_str = f"{val:02X}"
                self.output.append(out_str)
                self.last_change = f"PRINT R{dst:X} (HEX) -> {out_str}"
            elif mode == 0x1:
                signed_val = val - 0x100 if (val & 0x80) else val
                out_str = str(signed_val)
                self.output.append(out_str)
                self.last_change = f"PRINT R{dst:X} (DEC) -> {out_str}"
            elif mode == 0x2:
                out_str = chr(val)
                self.output.append(out_str)
                self.last_change = f"PRINT R{dst:X} (ASCII) -> {out_str!r}"
            elif mode == 0x3:
                f8_val = float8_to_decimal(format(val, "08b"))
                out_str = str(f8_val)
                self.output.append(out_str)
                self.last_change = f"PRINT R{dst:X} (FLOAT8) -> {out_str}"
            else:
                self.halted = True
                self.halt_pc = self.last_pc
                self.stop_reason = "INVALID PRINT MODE"
                self.last_change = f"INVALID PRINT MODE {mode:X} at PC={self.last_pc:02X}"
        else:
            self.last_change = "unhandled in CPU"

        if not self.halted and self.steps >= self.MAX_STEPS:
            self.halted = True
            self.halt_pc = self.last_pc
            self.stop_reason = "STEP LIMIT REACHED"
            self.last_change = (
                f"{self.last_change} | STEP LIMIT REACHED"
                if self.last_change
                else "STEP LIMIT REACHED"
            )

        return not self.halted

    def run(self, max_steps: int | None = None) -> list[str]:
        limit = self.MAX_STEPS if max_steps is None else max_steps
        trace_lines: list[str] = []

        while not self.halted and self.steps < limit:
            cont = self.step()
            trace_lines.append(self.format_trace())
            if not cont:
                break

        if not self.halted and self.steps >= limit:
            self.halted = True
            self.halt_pc = self.last_pc
            self.stop_reason = "STEP LIMIT REACHED"
            if trace_lines and "STEP LIMIT REACHED" not in trace_lines[-1]:
                self.last_change = (
                    f"{self.last_change} | STEP LIMIT REACHED"
                    if self.last_change
                    else "STEP LIMIT REACHED"
                )
                trace_lines[-1] = self.format_trace()

        return trace_lines
