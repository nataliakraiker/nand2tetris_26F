'''
N2T VM Translator, Project 7, CodeWriter class
stough F26

Example processes in a comment at the bottom. Some of these
ops are going to lead to a lot of assembly instructions.

Notes:
    - Following the API specified in N2T Ch 7
'''

import os
from vm_parser import (CommandType,
                        arithmetic_all,
                        arithmetic_comp,
                        arithmetic_binary,
                        arithmetic_unary)

# Would be a good idea to put together some standard snippets of code that are used over and over again.
# I'm thinking:
# push_d, pop_d: either take D and push it to the stack, or pop the stack into D.
# deref_push, deref_pop: take a segment and index, compute the address, then push or pop to that address.
#                       this is one is for local, argument, this, that. Those are ones where you do addr
#                       arithmetic.
# direct push and pop, for pointer and temp
standard_pushd = '@SP\nA=M\nM=D\n@SP\nM=M+1\n' # done in class but there's a more efficient version.


class CodeWriter(object):
    '''
    I put a bunch of dictionaries here to simplify some processing.
    python has string-formatting capabilities, see my video. For example
    s = '@{}\nD=M\nA=M...{}...'
    s.format('LCL', index)
    '''

    '''
    comparison ops are harder. They involve making a computation on
    x and y, optimistically assuming true (M=-1), then skipping ahead 
    if it was true, or else setting the value to false and falling through.
    The skip ahead has to be unique in the code, so we must keep track. 
    I'll keep that in the init, since it changes versus these others that
    are read only.
    I made a comp_boiler kind of static string that could be used for any
    of the logic ops, which require executing a comparison in assembly, 
    really hard to think about
    s = 'some string {} but also {{}}'
    s.format('first') -> s is now 'some string first but also {}'
    s.format('second') -> s is now 'some string first but also second'
    '''

    def __init__(self, outfile=None):
        if outfile is None:
            outfile = './Garbage.asm'
            print(f'CodeWriter: default outfile {outfile}.')
        self._outfile = outfile
        with open(self._outfile, 'w') as f:
            f.write(f'// CodeWriter Hack assembly output file {outfile}\n\n')
        # You'll have to keep track of comparison counts for the logic ops lt, gt, eq
        self.comp_counts = {
            'lt': 0,
            'eq': 0,
            'gt': 0
        }
        self.static_count = 0
        self.static_name = self.extract_static_name(self._outfile)
        self.current_function = ''
        self.return_count = 0

        def _write(self, asm):
            #Append generated assembly to the output file.
            with open(self._outfile, 'a') as f:
                f.write(asm)

        def writeLabel(self, label):
            #Writes assembly code that effects the label command.
            if self.current_function:
                label = f'{self.current_function}${label}'
            else: 
                label_name = label

                asm = f'({label_name})\n'
                self._write(asm)

        def writeGoto(self, label):
            #Writes assembly code that effects the goto command.
            if self.current_function:
                label = f'{self.current_function}${label}'
            else: 
                label_name = label

                asm = f'@{label_name}\n0;JMP\n'
                self._write(asm)

        def writeIf(self, label):
            #Writes assembly code that effects the if-goto command.
            if self.current_function:
                label = f'{self.current_function}${label}'
            else: 
                label_name = label

                asm = '@SP\nAM=M-1\nD=M\n'
                asm += f'@{label_name}\nD;JNE\n'
                self._write(asm)

        def writeFunction(self, functionName, numLocals):
            #Writes assembly code that effects the function command.
            self.current_function = functionName
            asm = f'({functionName})\n'
            for _ in range(numLocals):
                asm += '@0\nD=A\n@SP\nA=M\nM=D\n@SP\nM=M+1\n'
            self._write(asm)

        def WriteCall(self, functionName, numArgs):
            #Writes assembly code that effects the call command.
            return_label = f'{self.current_function}$ret.{self.return_count}'
            self.return_count += 1

            asm = f'@{return_label}\nD=A\n@SP\nA=M\nM=D\n@SP\nM=M+1\n'
            for segment in ['LCL', 'ARG', 'THIS', 'THAT']:
                asm += f'@{segment}\nD=M\n@SP\nA=M\nM=D\n@SP\nM=M+1\n'
            asm += f'@SP\nD=M\n@5\nD=D-A\n@{numArgs}\nD=D-A\n@ARG\nM=D\n'
            asm += '@SP\nD=M\n@LCL\nM=D\n'
            asm += f'@{functionName}\n0;JMP\n'
            asm += f'({return_label})\n'
            self._write(asm)

        def writeReturn(self):
            #Writes assembly code that effects the return command.
            asm = '@LCL\nD=M\n@R13\nM=D\n'
            asm += '@5\nA=D-A\nD=M\n@R14\nM=D\n'
            asm += '@SP\nAM=M-1\nD=M\n@ARG\nA=M\nM=D\n'
            asm += '@ARG\nD=M+1\n@SP\nM=D\n'
            for segment, offset in zip(['THAT', 'THIS', 'ARG', 'LCL'], range(1, 5)):
                asm += f'@R13\nD=M\n@{offset}\nA=D-A\nD=M\n@{segment}\nM=D\n'
            asm += '@R14\nA=M\n0;JMP\n'
            self._write(asm)

        def writeInit(self):
            #Writes assembly code that effects the bootstrap code.
            asm = '@256\nD=A\n@SP\nM=D\n'
            self._write(asm)
            self.writeCall('Sys.init', 0)

    def writeArithmetic(self, command: str):
        '''
        Write asm for the arithmetic op. all of these ops require 
        one or two stack operands, perform an op, then push the result
        back on the stack. Could use the temp registers R13-15. 
        '''
        assert command in arithmetic_all, \
            f'CodeWriter writeArithmetic: unknown command {command}'
        asm = ''

        #binary operations
        if command in arithmetic_binary:
            # pop two elements off, do the math, push the result?
            # I used a function gettwo for part of this. Write all in asm.
            # with open(self._outfile, 'w') as f:
            #   f.write(somebigstringthatsolvesthisproblem) 
            asm += self.gettwo()

            if command == 'add':
                asm += 'M=M+D\n'
            elif command == 'sub':
                asm += 'M=M-D\n'
            elif command == 'and':
                asm += 'M=M&D\n'
            elif command == 'or':
                asm += 'M=M|D\n'

        #unary operations
        elif command in arithmetic_unary:
            # pop just one element, do the unary op and push the result. Write that all in asm.
            asm += self.getone()
            if command == 'neg':
                asm += 'M=-M\n'
            elif command == 'not':
                asm += 'M=!M\n'
        else: # comparison command. by elimination, must be in arithmetic_comp
            # This is an even bigger string. 
            count = self.comp_counts[command]
            self.comp_counts[command] += 1
            asm = self.gettwo()
            # calculate x-y
            asm += 'D=M-D\n'

            #jump to true if comparison is correct
            asm += f'@TRUE_{command}_{count}\nD;J{command.upper()}\n'

            # false result
            asm += 'D=0\n'
            asm += f'@FALSE_{command}_{count}\n'
            asm += '0;JMP\n'

            # True result

            asm += f'(TRUE_{command}_{count})\n'
            asm += 'D=-1\n'

            #stire result in the reamaining stack position
            asm += f'(FALSE_{command}_{count})\n'
            asm += '@SP\n'
            asm += 'A=M-1\n'
            asm += 'M=D\n'

            #write generated assembly to output file
        with open(self._outfile, 'a') as f:
            f.write(asm)
            



    def writePushPop(self, command: CommandType, segment: str, index: int):
        '''
        Write asm for the push or pop command. So, compute segement+index addr, then 
        either push to sp and update sp, or copy *sp-1 and decrement sp.
        push:
        // compute segment offset
        @SEGMENT 
        '''
        assert command in [CommandType.C_PUSH, CommandType.C_POP], \
            f'CodeWriter writePushPop: unknown command {command}'
        # DO WORK!!
        # this is writing assembly that corresponds to 
        # push segment i, pop segment i. Using potentially those standard
        # strings you maybe defined above. But some segments are treated
        # differently than others, so that's harder. 
        asm = ''

        #push command
        if command == CommandType.C_PUSH:
            if segment == 'constant':
                # push constant i: @i, D=A, push D to stack
                asm += f'@{index}\nD=A\n'
                asm += standard_pushd
            elif segment in ['local', 'argument', 'this', 'that']:
                # dereference the segment base address, add index, push that value to stack
                seg_map = {
                    'local': 'LCL',
                    'argument': 'ARG',
                    'this': 'THIS',
                    'that': 'THAT'
                }
                seg_base = seg_map[segment]
                asm += f'@{seg_base}\nD=M\n@{index}\nA=D+A\nD=M\n'
                asm += standard_pushd
            elif segment == 'temp':
                # temp is at R5-R12, so @R5 + index, push that value to stack
                temp_addr = 5 + index
                asm += f'@R{temp_addr}\nD=M\n'
                asm += standard_pushd
            elif segment == 'pointer':
                # pointer 0 is THIS (R3), pointer 1 is THAT (R4)
                pointer_addr = 3 + index
                asm += f'@R{pointer_addr}\nD=M\n'
                asm += standard_pushd
            elif segment == 'static':
                # static variables are named as filename.index
                varname = f'{self.static_name}.{index}'
                asm += f'@{varname}\nD=M\n'
                asm += standard_pushd
            else:
                raise ValueError(f'Unknown segment {segment} for push command.')

            #pop command
        elif command == CommandType.C_POP:
            if segment in ['local', 'argument', 'this', 'that']:
                seg_map = {
                    'local': 'LCL',
                    'argument': 'ARG',
                    'this': 'THIS',
                    'that': 'THAT'
                }
                seg_base = seg_map[segment]
                # compute the address to pop into and store it in R13
                asm += f'@{seg_base}\nD=M\n@{index}\nD=D+A\n@R13\nM=D\n'
                # pop the value from stack into D
                asm += '@SP\nAM=M-1\nD=M\n'
                # store D into the computed address
                asm += '@R13\nA=M\nM=D\n'
            elif segment == 'temp':
                temp_addr = 5 + index
                asm += '@SP\nAM=M-1\nD=M\n'
                asm += f'@R{temp_addr}\nM=D\n'
            elif segment == 'pointer':
                pointer_addr = 3 + index
                asm += '@SP\nAM=M-1\nD=M\n'
                asm += f'@R{pointer_addr}\nM=D\n'
            elif segment == 'static':
                varname = f'{self.static_name}.{index}'
                asm += '@SP\nAM=M-1\nD=M\n'
                asm += f'@{varname}\nM=D\n'
            else:
                raise ValueError(f'Unknown segment {segment} for pop command.')
        with open(self._outfile, 'a') as f:
            f.write(asm)
        



    def gettwo(self):
        '''
        gettwo: pops the stack once, leaving D and M with y and x respectively,
        while sp points to (y or) the new stack top. This is the common first step for all binary ops.
        '''
        asm = ''
        asm = '@SP\n'
        asm += 'AM=M-1\n'  # decrement SP and set A to the new top of stack
        asm += 'D=M\n'     # store y in D
        asm += 'A=A-1\n'   # set A to the previous top of stack (x)
        # now M is x and D is y, and SP points to the new top of stack (where x is). This is the common first step for all binary ops.
        return asm 
        

    def getone(self):
        '''
        Like gettwo, leaving M with x but without decrementing the stack pointer. common first step
        for not/neg
        '''
        asm = ''
        asm = '@SP\n'
        asm += 'A=M-1\n'   # set A to the top of stack (x)
        # now M is x, and SP points to the new top of stack (where x is). This is the common first step for all unary ops.
        return asm

    def extract_static_name(self, filename):
        # doing some file path algorithm to the get name without the extension...
        base, file = os.path.split(filename)
        name, ext = os.path.splitext(file)
        return name
        
    def close(self):
        # finish with an infinite loop.
        with open(self._outfile, 'a') as f:
            f.write('(END)\n@END\n0;JMP\n')

    def writeComment(self, comment):
        # Writes the comment into the file, for debugging.
        with open(self._outfile, 'a') as f:
            f.write(f'\n//{comment}\n')

























'''
The CodeWriter class translates individual VM instructions into 
Hack assembly code snippets. For example `push local 3' should 
get RAM[local + 3] and copy its value into location 'sp' and then 
update sp. So maybe
@LCL
D=M
@3
A=D+A
D=M
@SP
A=M
M=D
@SP
M=M+1

Given the limited ops that the Hack platform is capable of, 
`pop this 5` will either require looping (there is no A+5), or 
else maybe:
@5
D=A
@THIS
D=D+A
@R13
M=D   // record this+5
@SP   // get value at stack top
AM=M-1
D=M
@R13  // record that value at this+5
A=M
M=D
@SP
M=M-1 // finishing popping from stack

Probably going to be smart to write little microhelper functions. 
'''