class Instruction: # Used to create objects with an opcode and optionally a value
    def __init__(self, operation: str, value=None):
        self.op = operation
        self.value = value

class Parser:
    def __init__(self):
        self.vaild_ops = ['PUSH', 'POP', 'ADD', 'SUB', 'MUL', 'DIV', 'DUP', 'SWAP', 'PRINT', 'JMP', 'JZ', 'JNZ', 'JEQ', 'HALT']
        self.labels = {}

    def validate(self, instruction: list):
        if not instruction:
            raise ValueError('Instruction cannot be empty.')
        if len(instruction) > 2:
            raise ValueError('An instruction can have at most one value.')

        if instruction[0] not in self.vaild_ops:
            raise ValueError('Invalid operation.')

        if len(instruction) == 2 and instruction[0] not in ['PUSH', 'JMP', 'JZ', 'JNZ', 'JEQ']:
            raise ValueError('Only PUSH, JMP, JZ, JNZ, and JEQ accept a value.')

    def validate_label(self, label: str):
        if len(label) < 2:
            raise ValueError('Labels must have a name.')
        
        if not label[0].islower():
            raise ValueError('Labels must start with a lowercase letter.')
        for char in label[:-1]:
            if not char.isalnum() and not char == '_':
                raise ValueError(f'Label "{label[:-1]}" syntax is invalid.')

        if label[:-1] in self.labels:
            raise ValueError(f'Label "{label[:-1]}" already exists.')

    def parse_instruction(self, instruction: str):
        if not isinstance(instruction, str):
            raise ValueError('Instruction must be text.')

        current_instruction = instruction.split()
        self.validate(current_instruction)

        if len(current_instruction) == 1:
            if current_instruction[0] in ['PUSH', 'JMP', 'JZ', 'JNZ', 'JEQ']:
                raise ValueError(f'{current_instruction[0]} requires a value.')
            return Instruction(current_instruction[0])

        if current_instruction[1] in self.labels:
            current_instruction[1] = self.labels[current_instruction[1]]
        try:
            value = float(current_instruction[1])
        except ValueError as exc:
            raise ValueError(f'{current_instruction[0]} requires a numeric value.') from exc
        return Instruction(current_instruction[0], value)

    def parse_program(self, program: str):
        self.labels = {}
        index = 0
        temp_program = []
        for line in program.splitlines():
            line = line.strip()
            if not line:
                continue
            elif line[-1] == ':':
                self.validate_label(line)
                self.labels[line[:-1]] = index
                continue
            else:
                temp_program.append(line)
                index += 1
                continue

        final_program = []
        for line in temp_program:
            line = line.strip()
            if line:
                final_program.append(self.parse_instruction(line))
        return final_program

class VM:
    def __init__(self, program: str):
        self.stack = []
        parser = Parser()
        self.program = parser.parse_program(program)
        for instruction in self.program:
            if instruction.op == 'PUSH' and instruction.value is not None:
                instruction.value = float(instruction.value)
        self.pc = 0
        self.running = True
        self.valid_ops = ['PUSH', 'POP', 'ADD', 'SUB', 'MUL', 'DIV', 'DUP', 'SWAP', 'PRINT', 'JMP', 'JZ', 'JNZ', 'JEQ', 'HALT']

    def add_to_program(self, instruction: Instruction): # Used to extend the program being run
        if instruction.op == 'PUSH' and instruction.value is not None:
            instruction.value = float(instruction.value)
        self.program.append(instruction)

    def halt(self): # Stops the program
        self.running = False

    def push(self, instruction: Instruction): # Add a value to the stack
        if instruction.value is not None:
            self.stack.append(instruction.value)

    def pop(self): # Remove the top layer of the stack
        if not self.stack:
            raise ValueError('POP requires a value on the stack.')
        self.stack.pop()

    def add(self): # Add the top two values on the stack and push the result
        if len(self.stack) < 2:
            raise ValueError('ADD requires at least two values on the stack.')
        sum_ = round(float(self.stack.pop() + self.stack.pop()), 3)
        self.stack.append(sum_)

    def sub(self): # Subtract the second to top item by the top item on the stack
        if len(self.stack) < 2:
            raise ValueError('SUB requires at least two values on the stack.')
        top = self.stack.pop()
        self.stack.append(round(float(self.stack.pop() - top), 3))

    def mul(self): # Multiply the top two items on the stack
        if len(self.stack) < 2:
            raise ValueError('MUL requires at least two values on the stack.')
        self.stack.append(round(float(self.stack.pop() * self.stack.pop()), 3))

    def div(self): # divide the second to top item by the top item on the stack
        if len(self.stack) < 2:
            raise ValueError('DIV requires at least two values on the stack.')
        top = self.stack.pop()
        if top == 0:
            self.stack.append(0.0)
            raise ValueError('The divisor cannot be zero.')
        self.stack.append(round(float(self.stack.pop() / top), 3))

    def dup(self): # Duplicate the item on top of the stack
        if not self.stack:
            raise ValueError('DUP requires a value on the stack.')
        self.stack.append(self.stack[-1])

    def swap(self): # Swap the top two values on the stack
        if len(self.stack) < 2:
            raise ValueError('SWAP requires at least two values on the stack')
        old_top = self.stack[-1]
        self.stack[-1] = self.stack[-2]
        self.stack[-2] = old_top

    def print_(self): # Print and preserve the top value on the stack
        if not self.stack:
            raise ValueError('PRINT requires a value on the stack.')
        print(self.stack[-1])

    def jmp(self, instruction: Instruction): # Jump to a specific index in the program
        if instruction.value is None:
            raise ValueError('JMP requires an index.')
        if not float(instruction.value).is_integer():
            raise ValueError('JMP requires a whole-number index.')

        target = int(instruction.value)
        if target < 0 or target >= len(self.program):
            raise ValueError('Index must be within possible program indexes.')
        self.pc = target

    def jz(self, instruction: Instruction): # Jump only if the top value of the stack is zero
        if not self.stack:
            raise ValueError('JZ requires a value on the stack.')
        if instruction.value is None:
            raise ValueError('JZ requires an index.')
        if not float(instruction.value).is_integer():
            raise ValueError('JZ requires a whole-number index.')

        target = int(instruction.value)
        if target < 0 or target >= len(self.program):
            raise ValueError('Index must be within possible program indexes.')
        if self.stack[-1] == 0.0:
            self.pc = target
            return True
        return False

    def jnz(self, instruction: Instruction): # Jump only if the top value of the stack is not zero
        if not self.stack:
            raise ValueError('JNZ requires a value on the stack.')
        if instruction.value is None:
            raise ValueError('JNZ requires an index.')
        if not float(instruction.value).is_integer():
            raise ValueError('JNZ requires a whole-number index.')

        target = int(instruction.value)
        if target < 0 or target >= len(self.program):
            raise ValueError('Index must be within possible program indexes.')
        if self.stack[-1] != 0.0:
            self.pc = target
            return True
        return False

    def jeq(self, instruction: Instruction): # Jump if top two stack values are equal
        if len(self.stack) < 2:
            raise ValueError('JEQ requires at least two values on the stack.')
        if instruction.value is None:
            raise ValueError('JEQ requires an index.')
        if not float(instruction.value).is_integer():
            raise ValueError('JEQ requires a whole-number index.')

        target = int(instruction.value)
        if target < 0 or target >= len(self.program):
            raise ValueError('Index must be within possible program indexes.')
        if self.stack[-1] == self.stack[-2]:
            self.pc = target
            return True
        return False

    def validate(self, instruction: Instruction): # Validate instuction operation and value
        if instruction.op not in self.valid_ops:
            raise ValueError('Invalid operation.')
        
        if instruction.op == 'PUSH':
            if not isinstance(instruction.value, (int, float)):
                raise ValueError('PUSH requires a numeric value.')

        if instruction.op == 'JMP':
            if (not isinstance(instruction.value, (int, float))
                    or not float(instruction.value).is_integer()):
                raise ValueError('JMP requires a whole-number index.')

        if instruction.op == 'JZ':
            if (not isinstance(instruction.value, (int, float))
                    or not float(instruction.value).is_integer()):
                raise ValueError('JZ requires a whole-number index.')

        if instruction.op == 'JNZ':
            if (not isinstance(instruction.value, (int, float))
                    or not float(instruction.value).is_integer()):
                raise ValueError('JNZ requires a whole-number index.')

        if instruction.op == 'JEQ':
            if (not isinstance(instruction.value, (int, float))
                    or not float(instruction.value).is_integer()):
                raise ValueError('JEQ requires a whole-number index.')

        if instruction.op not in ['PUSH', 'JMP', 'JZ', 'JNZ', 'JEQ'] and instruction.value is not None:
            raise ValueError('Invalid value.')

    def step(self): # Execute one instruction
        try:
            if self.pc < len(self.program):
                instruction = self.program[self.pc]
                self.validate(instruction)

                if instruction.op == 'PUSH':
                    self.push(instruction)
                elif instruction.op == 'POP':
                    self.pop()
                elif instruction.op == 'ADD':
                    self.add()
                elif instruction.op == 'SUB':
                    self.sub()
                elif instruction.op == 'MUL':
                    self.mul()
                elif instruction.op == 'DIV':
                    self.div()
                elif instruction.op == 'DUP':
                    self.dup()
                elif instruction.op == 'SWAP':
                    self.swap()
                elif instruction.op == 'PRINT':
                    self.print_()
                elif instruction.op == 'HALT':
                    self.halt()
                    return
                elif instruction.op == 'JMP':
                    self.jmp(instruction)
                    return
                elif instruction.op == 'JZ':
                    if self.jz(instruction):
                        return
                elif instruction.op == 'JNZ':
                    if self.jnz(instruction):
                        return
                elif instruction.op == 'JEQ':
                    if self.jeq(instruction):
                        return

                self.pc += 1
            else:
                self.halt()

        except ValueError as ve:
            print(ve)
            self.pc += 1

    def run(self): # Steps until a halt
        while self.running:
            self.step()