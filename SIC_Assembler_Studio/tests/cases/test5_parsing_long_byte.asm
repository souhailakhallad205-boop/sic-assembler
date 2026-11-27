. TEST 5 - parser robustness (spaces/periods in constants, ", X" spacing, comments),
.          negative WORD, and a 40-byte BYTE constant longer than one Text record
EDGETS START 5000
BEGIN  LDX   ZERO         . load index
LOOP   LDA   TBL, X       . a space before X is accepted
       STA   OUT,X
       TIX   LEN
       JLT   LOOP
ZERO   WORD  -1
LEN    WORD  3
MSG    BYTE  C'HI. THERE' . period and space inside the constant
TBL    BYTE  X'0102030405'
OUT    RESB  10
LONG   BYTE  C'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789ABCD'
       END   BEGIN
