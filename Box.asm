// Box.asm  --  capstone Part C,  K = 59
//
// While ANY key is pressed a black box is on the screen; when the key
// is released the box disappears.
//
// Numbers for K = 59:
//   start row   = 59           -> first word address = SCREEN + 32*59
//   height      = 20 rows
//   width       = 16 * ((59 mod 4) + 1) = 64 pixels = 4 words
//   row step    = 32 words (one screen row)
//
// Variables:  color (0 = white, -1 = black)
//             addr  (address of the first word of the row being drawn)
//             rows  (rows still left to draw)

(MAIN)
    @KBD
    D=M             // D = key code (0 if no key pressed)
    @PRESSED
    D;JNE           // key down -> go choose black
    @color
    M=0             // no key -> white (erases the box)
    @DRAW
    0;JMP
(PRESSED)
    @color
    M=-1            // key down -> black (all 16 bits = 1)

(DRAW)
    @SCREEN
    D=A
    @1888           // 32 * 59 = 1888 words down to row 59
    D=D+A           // D = SCREEN + 32*59 = 18272
    @addr
    M=D
    @20
    D=A
    @rows
    M=D             // 20 rows to draw

(ROW)
    @color
    D=M             // D = colour for this row
    @addr
    A=M             // A = first word of the row
    M=D             // word 0
    A=A+1
    M=D             // word 1
    A=A+1
    M=D             // word 2
    A=A+1
    M=D             // word 3  (4 words = 64 pixels)
    @32
    D=A
    @addr
    M=D+M           // addr = addr + 32  -> same spot, next row down
    @rows
    MD=M-1          // one row done
    @ROW
    D;JGT           // rows left? draw the next one
    @MAIN
    0;JMP           // forever: look at the keyboard again
