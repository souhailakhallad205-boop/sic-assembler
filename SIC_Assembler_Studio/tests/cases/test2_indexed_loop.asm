. TEST 2 - all 7 instructions, indexed addressing, BYTE C'' and X'', RESB, 30-byte split
LOOPEX START 2000
       LDX   ZERO
LOOP   LDA   STR1,X
       STA   STR2,X
       ADD   ONE
       COMP  MAX
       TIX   LEN
       JLT   LOOP
ZERO   WORD  0
ONE    WORD  1
MAX    WORD  90
LEN    WORD  5
STR1   BYTE  C'HELLO'
FLAG   BYTE  X'0A1F'
STR2   RESB  5
       END   2000
