## Stack-Based Programming Language

This is a language written entirely by me, called blang. Blang uses a stack-based execution model, where values can be pushed to the stack, popped off the stack, operated on, or compared, there are also commands that show you the state of the stack, go to other places in the program, or end the program entirely. Programs are interpreted, not compiled, and run sequentially unless a jump modifies the program counter.

Run `main.py`, then enter a `.blang` file path at the prompt. Paths are relative to the project folder, so you can enter `examples/div-by-two.blang` or `my-program.blang` for a file in the project folder. Enter `END` to exit.

### Commands
---
-`PUSH <value>`: Places value onto the top of the stack. 

-`POP`: Removes the value on top of the stack. 

-`ADD`: Adds the top and second-to-top value together and pushes the result to the stack, while popping off the operands. 

-`SUB`: Subtracts the second-to-top value by the top value and pushes the result to the stack, while popping off the operands. 

-`MUL`: Multiplies the top and second-to-top value and pushes the result to the stack, while popping off the operands. 

-`DIV`: Divides the second-to-top value by the top value and pushes the result to the stack, while popping off the operands. 

-`DUP`: Pushes the top value on the stack onto the top of the stack. 

-`SWAP`: Swaps the position of the top and second-to-top value on the stack. 

-`PRINT`: Prints the top item on the stack without removing it. 

-`HALT`: Stops program execution.

-`JMP <value>`: Jumps to the program instruction index at value or a label with the name of value.

-`JZ <value>`: Performs a JMP if the value on top of the stack equals zero while preserving the value on top of the stack. 

-`JNZ <value>`: Performs a JMP if the value on top of the stack does not equal zero while preserving the value on top of the stack. 

-`JEQ <value>`: Performs a JMP if the value on top of the stack equals the second-to-top value while preserving the values. 

-`<label>:`: Defines a label that can be used by jump instructions in place of a numerical instruction index. Label names must start with a lowercase letter and may contain only alphanumeric characters and underscores.