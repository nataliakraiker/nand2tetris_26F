'''
N2T Project 7 Virtual Machine 1, VM Translater
stough F26

The VM Translator takes .vm already compiled to the 
virtual machine spec, and translates those codes 
(push/pop different segments, compute stack ops) into
the associated Hack assembly mnemonics (@var, AM=M-1,...). 
(Proj 6 Assembler was the one traslates that to binary 
that runs on the Hack architecture.)

So here the script's job is to mindlessly use the Parser
and CodeWriter to perform the translation.

This version does not have to account for function, call,
return, if, goto, label. That's a lot of action that 
we can worry about in Ch. 8 :-{
'''


from vm_codewriter import CodeWriter
from vm_parser import (CommandType,
                       Parser)
import os
import sys


def vm_translate(inputfile):
    #determine if input is a file or directory
    if os.path.isdir(inputfile):
        vm_files = [
            os.path.join(inputfile, filename)
            for filename in stored(os.listdir(inputfile))
            if filename.endswith('.vm')
        ]

        folder_name = os.path.basename
        outputfile = os.path.join(inputfile, folder_name + '.asm')

        directory_mode = True
    else:
        vm_files = [inputfile]
        outputfile = inputfile.replace('.vm', '.asm')
        directory_mode = False

    #create a codewriter for all filed
    coder = CodeWriter(outputfile)

    #initialize the stack for directory translation
    if directory_mode:
        coder.writeInit()

    #translate each file in the list
    for vm_file in vm_files:
        parser = Parser(vm_file)
        #set static file name for codewriter
        coder,static_name = os.path.splitext(os.path.basename(vm_file))[0]
        coder.writeComment(f'VMTranslator: translating {vm_file}.')

        while parser.hasMoreLines():
            parser.advance()

            command = parser.commandType()
            if command == CommandType.C_ARITHMETIC:
                coder.writeArithmetic(parser.arg1())
            elif command == CommandType.C_PUSH or command == CommandType.C_POP:
                coder.writePushPop(command, parser.arg1(), parser.arg2())
            elif command == CommandType.C_LABEL:
                coder.writeLabel(parser.arg1())
            elif command == CommandType.C_GOTO:
                coder.writeGoto(parser.arg1())
            elif command == CommandType.C_IF:
                coder.writeIf(parser.arg1())
            elif command == CommandType.C_FUNCTION:
                coder.writeFunction(parser.arg1(), parser.arg2())
            elif command == CommandType.C_CALL:
                coder.writeCall(parser.arg1(), parser.arg2())
            elif command == CommandType.C_RETURN:
                coder.writeReturn()

  
    coder.writeComment('VMTranslator: finished translation.')
    coder.close()


if __name__ == '__main__':
    vm_translate(sys.argv[1])