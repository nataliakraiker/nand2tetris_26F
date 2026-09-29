// This file is part of www.nand2tetris.org
// and the book "The Elements of Computing Systems"
// by Nisan and Schocken, MIT Press.
// File name: projects/4/Fill.asm

// Runs an infinite loop that listens to the keyboard input. 
// When a key is pressed (any key), the program blackens the screen,
// i.e. writes "black" in every pixel. When no key is pressed, 
// the screen should be cleared.

//// Replace this comment with your code.



    (LOOP)
    @KBD
    D=M  //D=keyboard input
    @BLACK
    D;JNE  

    @WHITE
    0;JMP  //go to WHITE

(BLACK)
    @SCREEN
    D=A  // D=address of SCREEN
    @address
    M=D  // address=SCREEN

    @8192
    D=A  // D=8192
    @count
    M=D  // count=8192

(BLACK_LOOP)
    @address
    A=M  
    M=-1  //black pixel


    @address
    M=M+1  //address=address+1

    @count
    M=M-1  
    D=M

    @BLACK_LOOP
    D;JGT  //if count>0, go to BLACK_LOOP


    @LOOP
    0;JMP 

(WHITE)
    @SCREEN
    D=A  //D=address of WHITE
    @address 
    M=D  // address=WHITE

    @8192
    D=A // D=number of screen words
    @count
    M=D  //count=8192

(WHITE_LOOP)
    @address
    A=M  //A=address
    M=0 //  white pixel

    @address
    M=M+1  //address=address+1
    @count
    M=M-1  //count=count-1
    D=M

    @WHITE_LOOP
    D;JGT  //if count>0, go to WHITE_LOOP

    @LOOP
    0;JMP 




