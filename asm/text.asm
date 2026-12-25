; Text renderer for the English build. Assembled by tools/insert.py (armips) over the unpacked SLPS_201.87.
; Replaces fontMakeRasterPlain + fontMakeRaster (0x1aed40-0x1aff10) and the bodies of their three callers.
;
; Text units stay 16 bits, so every reader that skips to a 0000 unit still works:
;   first byte 81-ea,f0  Shift-JIS character, drawn as the original did
;   first byte 01-7e     two Latin characters; second byte 00 = only one
;   7f 01, offset        text in the pool behind the font (strings too long for their slot)
; The typewriter reveals one unit per step. MesWidth holds 23 steps a line: later units join the last step.
; Full-width letters and digits (names in saves, PsiItoS, the numbers of the range lines) use the Latin glyphs.
; FontDecodePlain only: if the text starts with a single Latin character (the name-entry grid), every single one fills a
; 27 px cell, centred. Message boxes use FontDecodePlain too: their packed text is drawn as usual.

.ps2
.open EXE_IN, EXE_OUT, 0x000fff80

GLYPHS        equ 1648        ; glyphs in the original font; the Latin ones follow, code 1 first
CELL          equ 27
POOL          equ 0x1c + (1 + GLYPHS + 127) * 108
STEPS         equ 23
FontWidth     equ 0x35e870
FontReplace   equ 0x35e8b0
FontAddr      equ 0x2c620c
fontGetFontCode equ 0x1aff10
SaloName      equ 0x35f2f4        ; SaloData+0xe4, 36 bytes

HERO          equ 0x1afef0        ; 32 bytes

.org 0x1aed40
.area HERO - 0x1aed40

; a0 text, a1 colour, a2 pixels (0 = only measure), a3 x, t0 y, t1 bytes per row, t2 plain -> v0 width
drawText:
    addiu   sp, sp, -0xb0
    sq      ra, 0x00(sp)
    sq      s0, 0x10(sp)
    sq      s1, 0x20(sp)
    sq      s2, 0x30(sp)
    sq      s3, 0x40(sp)
    sq      s4, 0x50(sp)
    sq      s5, 0x60(sp)
    sq      s6, 0x70(sp)
    sq      s7, 0x80(sp)
    sq      fp, 0x90(sp)
    addu    s0, a0, zero            ; text
    andi    s1, a1, 0xffff
    sll     s1, s1, 4               ; palette row
    addu    s2, a2, zero
    beqz    a2, @@measure
    nop
    mult    t0, t1
    mflo    v0
    addu    s2, s2, a3
    addu    s2, s2, v0              ; first pixel, 0 = measure
@@measure:
    addu    s3, zero, zero          ; width so far
    addu    s4, zero, zero          ; steps stored
    addu    s5, zero, zero          ; width of this step
    addu    s6, zero, zero          ; text to return to after a macro
    addu    s7, t1, zero
    lhu     t0, 0(s0)               ; plain text that starts with a one-letter unit is the name-entry grid
    sltiu   t0, t0, 0x80
    and     t0, t0, t2
    sll     t0, t0, 1
    or      t2, t2, t0              ; bit 0 plain, bit 1 grid
    sw      t2, 0xa0(sp)
@@unit:
    lbu     t0, 0(s0)
    lbu     t1, 1(s0)
    or      v0, t0, t1
    beqz    v0, @@end
    addiu   s0, s0, 2
    sltiu   v0, t0, 0x80
    beqz    v0, @@sjis
    lw      t2, 0xa0(sp)
    addiu   v0, t0, -0x7f
    bnez    v0, @@isLatin
    lui     v1, hi(FontAddr)
    lw      v0, lo(FontAddr)(v1)    ; 7f 01 + u16: text stored after the font, offset in units
    lhu     t0, 0(s0)
    addiu   s0, s0, 2
    sll     t0, t0, 1
    addu    v0, v0, t0
    lui     v1, hi(POOL)
    addiu   v1, v1, lo(POOL)
    b       @@call
    addu    v0, v0, v1
@@isLatin:
    addu    fp, t1, zero            ; second character
    bnez    t1, @@latin
    addu    a0, t0, zero
    andi    v0, t2, 2
    bnez    v0, @@cell
    nop
@@latin:
    jal     latinGlyph
    nop
    jal     drawGlyph
    addu    a3, zero, zero
    beqz    fp, @@step
    addu    a0, fp, zero
    b       @@latin
    addu    fp, zero, zero
@@cell:
    jal     latinGlyph
    nop
    addiu   a3, zero, CELL
    subu    a3, a3, a2
    srl     a3, a3, 1               ; clear columns left of the glyph
    jal     drawGlyph
    addiu   a2, zero, CELL
    b       @@step
    nop

@@sjis:
    sll     t0, t0, 8
    or      a0, t0, t1
    ori     v0, zero, 0x8740
    subu    v0, a0, v0
    sltiu   v1, v0, 8
    beqz    v1, @@notMacro
    sll     v0, v0, 5
    lui     v1, hi(FontReplace)
    addiu   v1, v1, lo(FontReplace)
    addu    v0, v0, v1
@@call:                             ; go on at v0, come back after its end
    sltiu   v1, s6, 3
    beqz    v1, @@unit              ; nested too deep: skip it
    sll     v1, s6, 2
    addu    v1, v1, sp
    sw      s0, 0xa4(v1)
    addiu   s6, s6, 1
    b       @@unit
    addu    s0, v0, zero
@@notMacro:
    addu    fp, zero, zero
    ori     v0, zero, 0x824f
    subu    v0, a0, v0
    sltiu   v1, v0, 10
    bnez    v1, @@latin2
    addiu   v1, v0, 0x30
    addiu   v0, v0, -0x11           ; 8260 = A
    sltiu   v1, v0, 26
    bnez    v1, @@latin2
    addiu   v1, v0, 0x41
    addiu   v0, v0, -0x21           ; 8281 = a
    sltiu   v1, v0, 26
    bnez    v1, @@latin2
    addiu   v1, v0, 0x61
@@glyph:
    jal     fontGetFontCode         ; leaves t3 alone
    addu    t3, a0, zero
    jal     jpGlyph
    lw      t2, 0xa0(sp)
    jal     drawGlyph
    nop
@@step:
    bnez    s6, @@unit              ; a macro is one step
    nop
@@store:
    lui     v1, hi(FontWidth)
    addiu   v1, v1, lo(FontWidth)
    sltiu   v0, s4, STEPS
    bnez    v0, @@new
    sll     v0, s4, 1
    addu    v0, v0, v1              ; full: widen the last step
    lhu     t0, -2(v0)
    addu    t0, t0, s5
    sh      t0, -2(v0)
    b       @@unit
    addu    s5, zero, zero
@@new:
    addu    v0, v0, v1
    sh      s5, 0(v0)
    addiu   s4, s4, 1
    b       @@unit
    addu    s5, zero, zero
@@latin2:
    b       @@latin
    addu    a0, v1, zero

@@end:
    beqz    s6, @@done
    addiu   s6, s6, -1
    sll     v1, s6, 2
    addu    v1, v1, sp
    b       @@step                  ; stored once the outermost one ends
    lw      s0, 0xa4(v1)
@@done:
    lui     v1, hi(FontWidth)
    addiu   v1, v1, lo(FontWidth)
    sll     v0, s4, 1
    addu    v0, v0, v1
    sh      zero, 0(v0)
    beqz    s2, @@return
    addiu   t0, s3, 63              ; clear up to the next multiple of 64, as the original
    addiu   v0, zero, -64
    and     t0, t0, v0
    sltu    v0, s7, t0
    movn    t0, s7, v0
    subu    t0, t0, s3
    blez    t0, @@return
    addu    t1, s2, s3
    addiu   t2, zero, CELL
@@clearRow:
    addu    v0, t1, zero
    addu    v1, t1, t0
@@clear:
    sb      zero, 0(v0)
    addiu   v0, v0, 1
    bne     v0, v1, @@clear
    nop
    addiu   t2, t2, -1
    bnez    t2, @@clearRow
    addu    t1, t1, s7
@@return:
    addu    v0, s3, zero
    lq      ra, 0x00(sp)
    lq      s0, 0x10(sp)
    lq      s1, 0x20(sp)
    lq      s2, 0x30(sp)
    lq      s3, 0x40(sp)
    lq      s4, 0x50(sp)
    lq      s5, 0x60(sp)
    lq      s6, 0x70(sp)
    lq      s7, 0x80(sp)
    lq      fp, 0x90(sp)
    jr      ra
    addiu   sp, sp, 0xb0

; a0 code 1-7f -> a0 glyph rows, a1 columns to drop on the left, a2 advance
latinGlyph:
    addiu   v0, a0, GLYPHS
    sll     v1, v0, 3
    addu    v1, v1, v0              ; *9
    sll     v0, v1, 2
    subu    v0, v0, v1              ; *27
    sll     v0, v0, 2               ; *108
    lui     v1, hi(FontAddr)
    lw      v1, lo(FontAddr)(v1)
    addu    a0, v0, v1
    addiu   a0, a0, 0x1c
    lbu     a2, 3(a0)
    andi    a2, a2, 0x1f
    jr      ra
    addu    a1, zero, zero

; v0 glyph number, t3 Shift-JIS code, t2 plain -> a0 rows, a1 columns to drop, a2 advance, a3 = 0.
; Spacing rules of the original: ink width + 4 (27 at most), fixed values for a few marks; plain = 27.
jpGlyph:
    sll     v1, v0, 3
    addu    v1, v1, v0
    sll     v0, v1, 2
    subu    v0, v0, v1
    sll     v0, v0, 2
    lui     v1, hi(FontAddr)
    lw      v1, lo(FontAddr)(v1)
    addu    a0, v0, v1
    addiu   a0, a0, 0x1c
    addu    a1, zero, zero
    addu    a3, zero, zero
    bnez    t2, @@ret
    addiu   a2, zero, CELL
    ori     v0, zero, 0x8145
    sltu    v0, t3, v0
    bnez    v0, @@ret
    addiu   a2, zero, 16
    addu    t0, zero, zero          ; columns with ink
    addu    v0, a0, zero
    addiu   v1, a0, CELL * 4
@@rows:
    lw      t1, 0(v0)
    addiu   v0, v0, 4
    bne     v0, v1, @@rows
    or      t0, t0, t1
    ; the rows are big-endian: swap the OR once
    srl     t1, t0, 24
    srl     v0, t0, 8
    andi    v0, v0, 0xff00
    or      t1, t1, v0
    andi    v0, t0, 0xff00
    sll     v0, v0, 8
    or      t1, t1, v0
    sll     v0, t0, 24
    or      t0, t1, v0
    srl     t0, t0, 5
    sll     t0, t0, 5
    beqz    t0, @@blank
    addiu   a2, zero, 32
@@left:
    bltz    t0, @@right
    addu    t1, t0, zero
    sll     t0, t0, 1
    b       @@left
    addiu   a1, a1, 1
@@right:                            ; a2 = 32 - trailing zeros = ink width
    andi    v0, t1, 1
    bnez    v0, @@ink
    srl     t1, t1, 1
    b       @@right
    addiu   a2, a2, -1
@@blank:
    addiu   a1, zero, CELL
    addu    a2, zero, zero
@@ink:
    addiu   a2, a2, 4
    sltiu   v0, a2, 28
    bnez    v0, @@marks
    nop
    addiu   a2, zero, CELL
@@marks:
    ori     v0, zero, 0x8146
    beq     t3, v0, @@five
    ori     v0, zero, 0x8148
    beq     t3, v0, @@five
    ori     v0, zero, 0x8149
    beq     t3, v0, @@five
    ori     v0, zero, 0x8163
    beq     t3, v0, @@ellipsis
    ori     v0, zero, 0xf041
    beq     t3, v0, @@three
    ori     v0, zero, 0xf042
    bne     t3, v0, @@ret
    nop
    addiu   a1, zero, 2
    b       @@ret
    addiu   a2, a2, 2
@@five:
    addiu   a1, zero, 5
    b       @@ret
    addiu   a2, a2, 5
@@three:
    addiu   a1, zero, 3
    b       @@ret
    addiu   a2, a2, 3
@@ellipsis:
    addiu   a1, zero, 2
    addiu   a2, zero, CELL
@@ret:
    jr      ra
    nop

; a0 rows, a1 columns to drop, a2 advance, a3 clear columns first. Draws a whole 27x27 cell at s2 + s3 (the next
; glyph covers the rest), ink = 1, shadow one right and two down = 2. Advances s3 and s5.
drawGlyph:
    beqz    s2, @@advance
    subu    t9, s7, s3              ; columns left in the row
    blez    t9, @@advance
    sltiu   v0, t9, CELL
    bnez    v0, @@narrow
    addu    t8, s2, s3
    addiu   t9, zero, CELL
@@narrow:
    addiu   t7, zero, CELL          ; rows
    addu    t5, zero, zero          ; the row above
    addu    t6, zero, zero          ; two rows above
@@row:
    lbu     t0, 0(a0)
    lbu     v0, 1(a0)
    sll     t0, t0, 8
    or      t0, t0, v0
    lbu     v0, 2(a0)
    sll     t0, t0, 8
    or      t0, t0, v0
    lbu     v0, 3(a0)
    sll     t0, t0, 8
    andi    v0, v0, 0xe0            ; 27 columns; the low bits are not pixels
    or      t0, t0, v0
    sllv    t0, t0, a1
    srlv    t0, t0, a3
    srl     t1, t6, 1               ; shadow
    addu    t6, t5, zero
    addu    t5, t0, zero
    addu    t2, t8, zero
    addu    t3, t8, t9
@@pixel:
    srl     v0, t0, 31
    srl     v1, t1, 31
    sll     v1, v1, 1
    or      v0, v0, v1
    or      v0, v0, s1
    sb      v0, 0(t2)
    addiu   t2, t2, 1
    sll     t0, t0, 1
    bne     t2, t3, @@pixel
    sll     t1, t1, 1
    addiu   a0, a0, 4
    addiu   t7, t7, -1
    bnez    t7, @@row
    addu    t8, t8, s7
@@advance:
    addu    s3, s3, a2
    jr      ra
    addu    s5, s5, a2

; Length in kanji cells, rounded up: the message boxes pick their size from it.
textCells:
    addiu   sp, sp, -0x10
    sq      ra, 0(sp)
    addu    a2, zero, zero
    addu    a1, zero, zero
    jal     drawText
    addu    t2, zero, zero
    addiu   v0, v0, CELL - 1
    addiu   v1, zero, CELL
    divu    zero, v0, v1
    mflo    v0
    lq      ra, 0(sp)
    jr      ra
    addiu   sp, sp, 0x10

; Length in units: the name-entry screen counts typed characters.
textUnits:
    addu    v0, zero, zero
@@next:
    lhu     v1, 0(a0)
    beqz    v1, @@out
    addiu   a0, a0, 2
    b       @@next
    addiu   v0, v0, 1
@@out:
    jr      ra
    nop

.definelabel FREE_CODE, .
.endarea

.org 0x1b0270                       ; FontGetLength
.area 0x1c
    j       textCells
    nop
.endarea
.org 0x1b0290                       ; FontDecodePlain
.area 0x178
    j       drawText
    addiu   t2, zero, 1
.endarea
.org 0x1b0410                       ; FontDecode
.area 0x178
    j       drawText
    addu    t2, zero, zero
.endarea

.org 0x22ad58                       ; NameMain: characters typed so far
    jal     textUnits

.org 0x195588                       ; EsmCaptionName: the colon after a speaker's name
    addiu   v1, zero, 0x3a

; The hero's default name, one letter per unit (the name-entry screen edits it): insert.py writes it at HERO.
.org 0x1b0210                       ; FontInitReplace
    lui     v1, hi(HERO)
.org 0x1b0218
    addiu   a2, v1, lo(HERO)
.org 0x1b08b4                       ; FontInit
    lui     v0, hi(HERO)
.org 0x1b08bc
    addiu   a0, v0, lo(HERO)

.org 0x1b0864                       ; FontInit: room for the longer font file (0x2d000 -> 0x40000)
    lui     v0, 4
.org 0x1b086c
    ori     a0, v0, 0

.org 0x19de8c                       ; PsiInit: two script buffers, 0x14000 -> 0x20000 bytes
    lui     v0, 2
.org 0x19de90
    ori     a0, v0, 0

; saloMakeSavePointName: "Chapter " + numeral, then the place ("World Map", "Battle " + number), or only "Clear".
; The original copied one character a piece; this copies whole strings, "Chapter " first.
; a0 save header: +18 place (0 world map, 1 battle, 3 clear), +34 chapter, +38 battle number -> v0 text
.org 0x1b1e10
.area 0x1b0
savePointName:
    addiu   sp, sp, -0x10
    sd      ra, 0(sp)
    lui     v0, hi(SaloName)
    addiu   v0, v0, lo(SaloName)
    lw      t0, 0x18(a0)
    addiu   t1, zero, 3
    lui     a1, hi(0x2bfbd0)        ; "Clear"
    beq     t0, t1, @@last
    addiu   a1, a1, lo(0x2bfbd0)
    lui     a1, hi(0x2bfba8)        ; "Chapter "
    jal     append
    addiu   a1, a1, lo(0x2bfba8)
    lw      t1, 0x34(a0)
    lui     t2, hi(0x2b51e0)        ; numerals
    sll     t1, t1, 2
    addu    t2, t2, t1
    jal     append
    lw      a1, lo(0x2b51e0)(t2)
    lui     a1, hi(0x2bfbb8)        ; "World Map"
    beqz    t0, @@last
    addiu   a1, a1, lo(0x2bfbb8)
    addiu   t1, zero, 1
    bne     t0, t1, @@end
    nop
    lui     a1, hi(0x2bfbc8)        ; "Battle "
    jal     append
    addiu   a1, a1, lo(0x2bfbc8)
    lw      t1, 0x38(a0)
    lui     t2, hi(0x2b5210)        ; digits
    sll     t1, t1, 2
    addu    t2, t2, t1
    lw      a1, lo(0x2b5210)(t2)
@@last:
    jal     append
    nop
@@end:
    sh      zero, 0(v0)
    lui     v0, hi(SaloName)
    ld      ra, 0(sp)
    addiu   v0, v0, lo(SaloName)
    jr      ra
    addiu   sp, sp, 0x10

; copies the units at a1 to v0, both advance; uses a1, v1
append:
    lhu     v1, 0(a1)
    beqz    v1, @@done
    addiu   a1, a1, 2
    sh      v1, 0(v0)
    b       append
    addiu   v0, v0, 2
@@done:
    jr      ra
    nop
.endarea

; statViewSkillWinCallBack: "12/ 29" beside a weapon school's name. The names are wider now: the count and the slash move
; into the empty hundreds place after the slash (the highest value is 71), and all with the two icons 3 px to the right.
.org 0x1bca28
    addiu   a1, zero, 0xa6          ; was 0xa3
.org 0x1bca88
    addiu   a1, zero, 0xc1          ; was 0xbe
.org 0x1bcb1c
    addiu   a3, zero, 0x5d          ; was 0x50
.org 0x1bcb2c
    addiu   a1, zero, 0x81          ; was 0x74
.org 0x1bcba4
    addiu   a3, zero, 0x82          ; was 0x7f

; config menu, x of "Slow": clear of the cursor around the 1
.org 0x2b7654
    .word 305                       ; was 313

.close
