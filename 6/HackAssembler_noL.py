"""
Hack Assembler, without the symbol table. 
Stough, F26

The idea is to use the Parser to parse each relevant line,
and use the Code to translate binary.
"""

from parser_noL import Parser, InstructionType
from code_noL import Code
import os
import sys

def assembleNoL(filename):
    parse = Parser(filename)
    code = Code()

    print(f'{filename} has {len(parse.lines)} code lines.\n')

# Pass 1, build symbol table by finding labels and their addresses. 

    symbolTable = {}
#add predefined symbols to symbolTable
    symbolTable['SP'] = 0
    symbolTable['LCL'] = 1
    symbolTable['ARG'] = 2
    symbolTable['THIS'] = 3
    symbolTable['THAT'] = 4
    symbolTable['SCREEN'] = 16384
    symbolTable['KBD'] = 24576
    #add R0-R15 to symbolTable
    for i in range(16):
        symbolTable['R' + str(i)] = i
    romAddress = 0 #start counting ROM instruction addresses at 0

    # Go through every line in the assembly file
    while parse.hasMoreLines():
        parse.advance()
        if parse.instructionType() == InstructionType.L_INSTRUCTION:
            # L-instruction, add to symbol table with current romAddress
            symbolTable[parse.symbol()] = romAddress
        else:
            # A or C instruction, increment romAddress
            romAddress += 1


    #PASS2: translate instructions
    #create a new parser to start reading from the beginning again
    parse = Parser(filename)
    outlines = [] #list that holds finished binary instructions

    #variables are assigned RAM addresses starting at 16
    nextVariableAddress = 16

    while parse.hasMoreLines():
        parse.advance()
        # Process the line, and append some binary string to outlines.
        if parse.instructionType() == InstructionType.A_INSTRUCTION:
            #A-instruction. convert to binary
            symbol = parse.symbol() #get the number or symbol after @
            if symbol.isdigit():
                val = int(symbol) # check if A instr contains a number, convert to integer
            elif symbol in symbolTable:
                val = symbolTable[symbol] #otherwise check if symbol is already in table & retrieve address
            else:
                val = nextVariableAddress
                symbolTable[symbol] = val #add new variable to symbol table
                nextVariableAddress += 1 #increment next available RAM address for variables
            binstr = f'{val:016b}' #convert to 16-bit binary string
            outlines.append(binstr)

        elif parse.instructionType() == InstructionType.C_INSTRUCTION:
            comp = parse.comp()
            jump = parse.jump()
            dest = parse.dest()
            binstr = '111' + code.comp(comp) + code.dest(dest) + code.jump(jump)
            outlines.append(binstr)

        

    #create output file name
    basename, ext = os.path.splitext(filename)
    outfilename = basename + '.hack'

    #write machine code to output file
    with open(outfilename, 'w') as outfile:
        for line in outlines:
            outfile.write(line + '\n')

    print(f'Wrote {len(outlines)} lines to {outfilename}.')




if __name__ == '__main__':
    assembleNoL(sys.argv[1])

        
            

        ### THIS IS WHERE YOU WILL DO THE WORK. and get ride of the above 'pass' statement when you do.

    # basename, ext = os.path.splitext(filename)
    # outfilename = basename + '.hack'
    # with open(outfilename, 'w') as outfile:
    #     for line in outlines:
    #         outfile.write(line + '\n')
    # print(f'Wrote {len(outlines)} lines to {outfilename}.\n')
        



