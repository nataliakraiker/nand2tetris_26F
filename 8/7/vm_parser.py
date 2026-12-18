'''
N2T VM Translator, Project 7, Parser
stough F26

Parser class and the CommandType constants
follow the API specified in N2T Ch 7.
'''

from enum import Enum

class CommandType(Enum):
    C_ARITMETIC = 0
    C_PUSH      = 1
    C_POP       = 2
    C_LABEL     = 3
    C_GOTO      = 4
    C_IF        = 5
    C_FUNCTION  = 6
    C_RETURN    = 7
    C_CALL      = 8
    C_NONE      = 9

arithmetic_all = [ 'add', 'sub', 'neg', 'eq', 'gt', 'lt', 'and', 'or', 'not' ]
arithmetic_comp = [ 'eq', 'gt', 'lt' ]
arithmetic_unary = [ 'neg', 'not' ]
arithmetic_binary = [ 'add', 'sub', 'and', 'or' ]

class Parser(object):
    def __init__(self, inputfile):
        self._inputfile = inputfile
        self._lines = []
        self._preprocessFile()
        self._cur = -1
        self._ctype = CommandType.C_NONE
        self._carg1 = None
        self._carg2 = None

    def hasMoreLines(self):
        #check whether there is another line to read
        return self._cur < len(self._lines) - 1

    def advance(self) -> None:
        # if there are more lines, then advance and interpret
        if self.hasMoreLines():
            self._cur += 1
            self._interpretLine()

    def curLine(self):
        assert self._cur >= 0, 'Parser error curLine: no current line.\n'
        return self._lines[self._cur]

    def commandType(self):
        assert self._ctype != CommandType.C_NONE, \
            f'Parser Error: no current line at #{self._cur}.\n'
        return self._ctype

    def arg1(self):
        assert self._ctype != CommandType.C_RETURN, \
            f'Parser Error: no arg1 for {self._lines[self._cur]}.\n'
        return self._carg1

    def arg2(self):
        assert self._ctype in [CommandType.C_PUSH, CommandType.C_POP, \
                               CommandType.C_FUNCTION, CommandType.C_CALL], \
                                f'Parser Error: no arg2 for {self._lines[self._cur]}.\n'
        return self._carg2

    def _interpretLine(self) -> None:
        line = self._lines[self._cur]

        # remove inline comments and split into tokens
        line = line.split('//')[0].strip()
        tokens = line.split()

        assert len(tokens) > 0, 'Parser Error: could not tokenize {line}.\n'
        command = tokens[0]
        
        # reset the arguments
        self._ctype = CommandType.C_NONE
        self._carg1 = None
        self._carg2 = None
        # Arithmetic and logical commands
        if command in arithmetic_all:
            self._ctype = CommandType.C_ARITHMETIC
            self._carg1 = command
            self._carg2 = None
        # Push command
        elif command == 'push':
            self._ctype = CommandType.C_PUSH
            self._carg1 = tokens[1]
            self._carg2 = int(tokens[2])
        # Pop command
        elif command == 'pop':
            self._ctype = CommandType.C_POP
            self._carg1 = tokens[1]
            self._carg2 = int(tokens[2])
        # Label command
        elif command == 'label':
            self._ctype = CommandType.C_LABEL
            self._carg1 = tokens[1]
            self._carg2 = None
        # Goto command
        elif command == 'goto':
            self._ctype = CommandType.C_GOTO
            self._carg1 = tokens[1]
            self._carg2 = None
        # If-goto command
        elif command == 'if-goto':
            self._ctype = CommandType.C_IF
            self._carg1 = tokens[1]
            self._carg2 = None
        #function declaration command
        elif command == 'function':
            self._ctype = CommandType.C_FUNCTION
            self._carg1 = tokens[1]
            self._carg2 = int(tokens[2])
        #function call command
        elif command == 'call':
            self._ctype = CommandType.C_CALL
            self._carg1 = tokens[1]
            self._carg2 = int(tokens[2])
        #return command
        elif command == 'return':
            self._ctype = CommandType.C_RETURN
            self._carg1 = None
            self._carg2 = None

        else:
            raise ValueError(f'Parser Error: unrecognized command {line}.\n')
        
        


    def _preprocessFile(self) -> None:
        '''
        Preprocess the input file, removing comments and whitespace, and storing
        the lines in self.lines.
        '''
        try:
            with open(self._inputfile, 'r') as f:
                all_lines = f.read().splitlines()
        except FileNotFoundError:
            print(f'Read Error: could not read {self._inputfile}.')
        except Exception as e:
            print(f'Unexpected Error: {e}')
        # filter the lines for comments and blanks:
        for line in all_lines:
            line = line.strip('//')[0].strip()  # remove comments and whitespace
            if line == '':
                continue 
            self._lines.append(line)


