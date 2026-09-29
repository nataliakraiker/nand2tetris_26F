// This file is part of www.nand2tetris.org
// and the book "The Elements of Computing Systems"
// by Nisan and Schocken, MIT Press.
// File name: projects/4/Mult.asm

// Multiplies R0 and R1 and stores the result in R2.
// (R0, R1, R2 refer to RAM[0], RAM[1], and RAM[2], respectively.)
// The algorithm is based on repetitive addition.

//// 
    @R2
    M=0  //R2=0
   
    @R1
    D=M   //D=value of R1
    @count
    M=D  //count=R1

(LOOP)
    @count
    D=M  //D=count
    @END
    D;JEQ  //if count=0, go to END

    @R0
    D=M  //D=R0
    @R2
    M=D+M  //R2=R2+R0

    @count
    M=M-1  //count=count-1
    @LOOP
    0;JMP  //go to LOOP

(END)
    @END
    0;JMP  //stay here forever
