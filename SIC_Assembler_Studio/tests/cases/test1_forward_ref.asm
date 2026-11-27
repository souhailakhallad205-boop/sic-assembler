. TEST 1 - forward references, LDA/ADD/STA/JLT/LDX, WORD, RESW gap, symbolic END
FWDTST START 1000
FIRST  LDA   ALPHA        . ALPHA is defined later (forward reference)
       ADD   BETA
       STA   GAMMA
       JLT   DONE         . forward reference to DONE
ALPHA  WORD  5
BETA   WORD  12
GAMMA  RESW  1
DONE   LDX   ALPHA
       END   FIRST
