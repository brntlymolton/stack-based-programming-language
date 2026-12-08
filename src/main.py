from constructors import VM, Parser

virtual_machine = VM('''
''')
parser = Parser()

def main():

    virtual_machine.run()
    virtual_machine.running = True

    while virtual_machine.running:
        line = input('> ')
        
        if line == 'END':
            break

        try:
            instruction = parser.parse_instruction(line)
        except ValueError:
            print('Invalid input.')
            continue

        virtual_machine.add_to_program(instruction)
        virtual_machine.step()
        print(virtual_machine.stack)

if __name__ == '__main__':
    main()