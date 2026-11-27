. TEST 4 - several RESB / RESW gaps: each gap closes the current Text record
GAPTST START 4000
       LDA   VAL1
       RESB  4
       STA   VAL2
       RESW  2
VAL1   WORD  100
       RESB  2
VAL2   WORD  200
       END   4000
