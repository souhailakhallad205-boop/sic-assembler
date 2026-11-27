. TEST 3 - 63 contiguous object-code bytes -> Text records of 30, 30 and 3 bytes
BIGTXT START 3000
       LDA   D1
       ADD   D2
       ADD   D3
       ADD   D4
       ADD   D5
       ADD   D6
       ADD   D7
       ADD   D8
       ADD   D9
       ADD   D10
       STA   D11
D1      WORD  1
D2      WORD  2
D3      WORD  3
D4      WORD  4
D5      WORD  5
D6      WORD  6
D7      WORD  7
D8      WORD  8
D9      WORD  9
D10     WORD  10
D11    RESW  1
       END   3000
