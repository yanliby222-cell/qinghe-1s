#!/usr/bin/env python3
"""
青禾微电脑 (Qinghe Microcomputer)
一台能跑代码的小电脑：8 位 CPU + 256 字节内存 + 汇编器。

用法：
  python3 micro.py            运行内置演示（斐波那契 + Hello）
  python3 micro.py fib        只跑斐波那契
  python3 micro.py hello      只跑 Hello
  python3 micro.py my.asm     运行你自己的汇编程序

指令集（R0-R3 四个寄存器，内存 256 字节）：
  LOADI Rn, 数      把数装进寄存器        例: LOADI R0, 10
  MOV   Rn, Rm      寄存器复制            例: MOV R1, R0
  ADD   Rn, Rm      Rn = Rn + Rm
  SUB   Rn, Rm      Rn = Rn - Rm
  MUL   Rn, Rm      Rn = Rn * Rm
  INC   Rn          Rn += 1
  DEC   Rn          Rn -= 1
  LOAD  Rn, [地址]  从内存读              例: LOAD R0, [200]
  STORE [地址], Rn  写进内存              例: STORE [200], R0
  CMP   Rn, Rm      比较，设置标志位
  JMP   标签        无条件跳转
  JZ    标签        相等时跳转
  JNZ   标签        不相等时跳转
  OUT   Rn          输出寄存器里的数
  OUTC  Rn          把寄存器当字符输出
  HALT              停机
标签写法：  loop:   （单独一行或写在指令前）
注释：      ; 后面是注释
"""

import sys

MEM_SIZE = 256
MAX_STEPS = 100000


class Microcomputer:
    def __init__(self):
        self.regs = [0, 0, 0, 0]      # R0-R3
        self.mem = bytearray(MEM_SIZE)
        self.pc = 0                   # 程序计数器
        self.zero = False             # 比较标志
        self.halted = False
        self.output = []

    def run(self, program):
        """program: 指令列表，每条是 (操作, 参数...)"""
        steps = 0
        while not self.halted and 0 <= self.pc < len(program):
            steps += 1
            if steps > MAX_STEPS:
                raise RuntimeError(f"超过 {MAX_STEPS} 步，可能死循环了")
            op, *args = program[self.pc]
            self.pc += 1
            self.execute(op, args)
        return self.output

    def execute(self, op, args):
        R = self.regs
        if op == "LOADI":
            R[args[0]] = args[1] & 0xFF
        elif op == "MOV":
            R[args[0]] = R[args[1]]
        elif op == "ADD":
            R[args[0]] = (R[args[0]] + R[args[1]]) & 0xFF
        elif op == "SUB":
            R[args[0]] = (R[args[0]] - R[args[1]]) & 0xFF
        elif op == "MUL":
            R[args[0]] = (R[args[0]] * R[args[1]]) & 0xFF
        elif op == "INC":
            R[args[0]] = (R[args[0]] + 1) & 0xFF
        elif op == "DEC":
            R[args[0]] = (R[args[0]] - 1) & 0xFF
        elif op == "LOAD":
            R[args[0]] = self.mem[args[1] % MEM_SIZE]
        elif op == "STORE":
            self.mem[args[0] % MEM_SIZE] = R[args[1]]
        elif op == "CMP":
            self.zero = R[args[0]] == R[args[1]]
        elif op == "JMP":
            self.pc = args[0]
        elif op == "JZ":
            if self.zero:
                self.pc = args[0]
        elif op == "JNZ":
            if not self.zero:
                self.pc = args[0]
        elif op == "OUT":
            self.output.append(str(R[args[0]]))
        elif op == "OUTC":
            self.output.append(chr(R[args[0]]))
        elif op == "HALT":
            self.halted = True
        else:
            raise ValueError(f"未知指令: {op}")


def assemble(source):
    """把汇编文本翻译成指令列表，处理标签。"""
    labels = {}
    lines = []
    for raw in source.splitlines():
        line = raw.split(";")[0].strip()
        if not line:
            continue
        if ":" in line:
            label, _, rest = line.partition(":")
            labels[label.strip()] = len(lines)
            line = rest.strip()
            if not line:
                continue
        lines.append(line)

    program = []
    for line in lines:
        parts = line.replace(",", " ").split()
        op = parts[0].upper()
        args = []
        for tok in parts[1:]:
            tok = tok.strip()
            if tok.upper().startswith("R") and tok[1:].isdigit():
                args.append(int(tok[1:]))
            elif tok.startswith("[") and tok.endswith("]"):
                args.append(int(tok[1:-1]))
            elif tok.lstrip("-").isdigit():
                args.append(int(tok))
            elif tok in labels:
                args.append(labels[tok])
            else:
                raise ValueError(f"看不懂的参数: {tok}（在 '{line}' 里）")
        program.append((op, *args))
    return program


FIB = """
; 斐波那契数列前 10 个
        LOADI R0, 0      ; a = 0
        LOADI R1, 1      ; b = 1
        LOADI R2, 10     ; 计数器
        LOADI R3, 0
loop:   OUT R0           ; 输出 a
        MOV R3, R0
        ADD R3, R1       ; R3 = a + b
        MOV R0, R1       ; a = b
        MOV R1, R3       ; b = a + b
        DEC R2
        LOADI R3, 0
        CMP R2, R3
        JNZ loop
        HALT
"""

HELLO = """
; 输出 Hello, Qinghe!
        LOADI R0, 72   ; H
        OUTC R0
        LOADI R0, 101  ; e
        OUTC R0
        LOADI R0, 108  ; l
        OUTC R0
        OUTC R0        ; l
        LOADI R0, 111  ; o
        OUTC R0
        LOADI R0, 44   ; ,
        OUTC R0
        LOADI R0, 32   ; 空格
        OUTC R0
        LOADI R0, 81   ; Q
        OUTC R0
        LOADI R0, 105  ; i
        OUTC R0
        LOADI R0, 110  ; n
        OUTC R0
        LOADI R0, 103  ; g
        OUTC R0
        LOADI R0, 104  ; h
        OUTC R0
        LOADI R0, 101  ; e
        OUTC R0
        LOADI R0, 33   ; !
        OUTC R0
        HALT
"""


def run_source(name, source):
    cpu = Microcomputer()
    out = cpu.run(assemble(source))
    # 数字输出用空格连，字符输出直接拼
    if name == "hello":
        print("".join(out))
    else:
        print(" ".join(out))
    print(f"  [寄存器 R0-R3 = {cpu.regs}]")


def main():
    arg = sys.argv[1] if len(sys.argv) > 1 else "demo"
    if arg == "demo":
        print("斐波那契前 10 个：")
        run_source("fib", FIB)
        print("打个招呼：")
        run_source("hello", HELLO)
    elif arg == "fib":
        run_source("fib", FIB)
    elif arg == "hello":
        run_source("hello", HELLO)
    else:
        with open(arg, encoding="utf-8") as f:
            run_source("custom", f.read())


if __name__ == "__main__":
    main()
