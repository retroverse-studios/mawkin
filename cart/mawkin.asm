; Mawkin: a small test. Is it scary? Two places so far: the field, and the corn behind the house.
;
; You stand in a field of scarecrows at night. Hold fire and your eyes are open: what you can see
; can't move. Let go and the screen is black: you hear recorded sound, and it can move.
;
; The last 2K of a 3E cartridge is always there at $F800. The 2K below it shows
; either a slice of ROM (pictures, sound) or 1K of RAM, where the view is put together. The two
; are never there at once, so everything copied goes by way of 32 bytes of the console's memory.
; Pictures are kept packed: see Column.
;
; The program is one straight line of control, not a state machine: Shut and Open are loops, and
; each leaves by jumping to the other. Every routine that takes TV time is entered at the end of a
; frame and leaves at the end of a frame.

        processor 6502
        INCLUDE "slices.inc"

VSYNC   = $40           ; the TV registers at their second address, clear of the bank switches
VBLANK  = $41
WSYNC   = $42
NUSIZ0  = $44
NUSIZ1  = $45
COLUP0  = $46
COLUP1  = $47
COLUPF  = $48
COLUBK  = $49
CTRLPF  = $4A
PF0     = $4D
PF1     = $4E
PF2     = $4F
RESP0   = $50
AUDC0   = $55
AUDC1   = $56
AUDF0   = $57
AUDF1   = $58
AUDV0   = $59
AUDV1   = $5A
GRP0    = $5B
GRP1    = $5C
HMP0    = $60
VDELP0  = $65
HMOVE   = $6A
INPT4   = $0C
RAMBANK = $3E
SLICE   = $3F
SWCHA   = $280
SWCHB   = $282
INTIM   = $284
TIM64T  = $296
T1024T  = $297

ROWS    = 96
VIEW    = $F000         ; the view in RAM, bottom row first: six columns of blocks, two of sprite,
WRITE   = $F400         ; the ink and the paper. RAM is written 1K above where it is read
INK     = VIEW+8*ROWS
PAPER   = VIEW+9*ROWS

STING   = 200           ; how long your eyes last: 400 TV frames
BLINK   = 22            ; the shortest time they stay shut
GLOOM   = 44            ; frames of dark for each of its steps. They add up from one blink to the next
SNEAK   = 125           ; and frames out of your sight, with your eyes open. They add up too
HUSH    = 34            ; how long you have to stand in the dark before you hear the key. Longer than a blink
CHIME   = 60            ; and from one clink to the next
PACE    = 28            ; between yours
IT      = 0             ; the mawkin's number

        SEG.U ZP
        ORG $80
buf     ds 32
px      ds 1            ; you, on a field of 7 by 7. 0,0 is the north west corner
py      ds 1
facing  ds 1            ; 0 north, 1 east, 2 south, 3 west
place   ds 1            ; 0 the field, 1 the corn
last    ds 1            ; the number of the last scarecrow: 4 in the field, 6 in the corn
figx    ds 7            ; the scarecrows. The first is the mawkin
figy    ds 7
vis     ds 7            ; where each is in the view, 0 to 23, or $FF
near    ds 1            ; the nearest: its number in the view, or $FF
keyfig  ds 1            ; whose pocket the key is in
haskey  ds 1
rnd     ds 2
frame   ds 1
sting   ds 1
shutT   ds 1            ; how long your eyes have been shut
beat    ds 1            ; frames until it moves, with your eyes open
gloom   ds 1            ; and with them shut
chime   ds 1            ; frames until the key clinks
warn    ds 1            ; it has breathed on you
nerve   ds 1            ; how many times running you have shut your eyes with it beside you
moveT   ds 1            ; TV frames until you can move again
needrel ds 1            ; fire has to be let go first
todo    ds 1            ; what the last frame led to: see Open
thick   ds 1            ; 192 if the mist is up
limit   ds 1            ; how far you can see
lid     ds 1
pulse   ds 1
src     ds 2
dst     ds 2
dstw    ds 2
slot    ds 1            ; the ROM slice to copy from
mode    ds 1
t0      ds 1
t1      ds 1
t2      ds 1
t3      ds 1
t4      ds 1
pack    ds 2            ; where a packed strip is read from
ptr     = src           ; sound, while it plays
nxt     = dst
half    = dst+1
byte    = dstw
left    = dstw+1        ; TV frames of sound to go
part    = mode          ; and until the next slice
        ECHO "RAM left for the stack:", $100-*

        MAC RULES       ; the rules have a slice of their own. Uses A
        lda #RULESLICE
        sta SLICE
        ENDM

        SEG CODE
        ORG $F000
; ---------------------------------------------------------------- the rules
; Is there something at t0,t1? C set if so. N set too if it is only the edge of the field; if it is
; a scarecrow, X is which. The mawkin does not count: At is asked about it first where it matters.
        SUBROUTINE
Blocked lda t0
        cmp #7
        bcs .out
        lda t1
        cmp #7
        bcs .out
        ldx last
.each   jsr At
        beq .yes
        dex
        bne .each
        clc
        rts
.out    lda #$FF
        sec
        rts
.yes    lda #0
        sec
        rts
        SUBROUTINE
At      lda figx,x
        cmp t0
        bne .not
        lda figy,x
        cmp t1
.not    rts

; X: how it sounds. Its footstep: near, not so near, far
        SUBROUTINE
StepSound
        ldx #IT
        jsr Near
        ldx #0
        cmp #3
        bcc .is
        inx
        cmp #6
        bcc .is
        inx
.is     lda place
        beq .stubble
        txa             ; in the corn it rustles: clips 10 to 12
        clc
        adc #10
        tax
.stubble rts
; The key: in reach, near, not so near, far. Clips 6 to 9
        SUBROUTINE
KeySound
        ldx haskey
        bne .none
        ldx keyfig
        jsr Near
        ldx #6
        cmp #2
        bcc .is
        inx
        cmp #4
        bcc .is
        inx
        cmp #6
        bcc .is
        inx
.is     rts
.none   ldx #$FF
        rts
; It hears you going through a pocket: two steps closer, but it won't take you while you are at it
        SUBROUTINE
Rummage lda #2
        sta t4
.again  ldx #IT
        jsr Near
        cmp #1
        beq .enough
        jsr Creep
        dec t4
        bne .again
.enough rts

; The mist drifts in and out as you blink, and it means nothing: only your ears can warn you. It
; comes one time in four and goes one time in two, so it is up for about a third of the game
        SUBROUTINE
Mist    ldx place       ; none in the corn: you can't see far as it is
        bne .same
        jsr Random
        ldx thick
        bne .up
        and #3
        bne .same
        lda #192
        bne .set
.up     and #1
        bne .same
.set    sta thick       ; 0 if it is going
.same   rts

; A: how many steps away scarecrow X is
        SUBROUTINE
Near    lda figx,x
        sec
        sbc px
        bcs .x
        eor #$FF
        adc #1
.x      sta t0
        lda figy,x
        sec
        sbc py
        bcs .y
        eor #$FF
        adc #1
.y      clc
        adc t0
        rts

; One step towards you, round anything in the way. It goes along the longer way first
        SUBROUTINE
Creep   lda px
        sec
        sbc figx
        ldx #1          ; X: the way to go east or west, 1 or 3
        bcs .e
        ldx #3
        eor #$FF
        adc #1
.e      sta t2
        lda py
        sec
        sbc figy
        ldy #2          ; Y: north or south, 0 or 2
        bcs .s
        ldy #0
        eor #$FF
        adc #1
.s      sta t3
        cmp t2
        bcs .tall
        stx t2          ; wider than it is tall: x first
        sty t3
        bcc .go
.tall   sty t2
        stx t3
.go     lda t2
        jsr Try
        lda t3
        jsr Try
        lda t3
        eor #2
        jsr Try
        rts
        SUBROUTINE
Try     tax             ; if it can, this goes and comes back past whoever called Creep's Try
        lda figx
        clc
        adc StepX,x
        sta t0
        lda figy
        clc
        adc StepY,x
        sta t1
        jsr Blocked
        bcs .cant
        lda t0
        sta figx
        lda t1
        sta figy
        pla
        pla
.cant   rts
StepX   .byte 0, 1, 0, $FF
StepY   .byte $FF, 0, 1, 0

; Where figure X is in the view: A is 0 to 23, or $FF if you can't see it. Uses t0 to t2
        SUBROUTINE
Seen    lda figx,x
        sec
        sbc px
        sta t0          ; east of you
        lda figy,x
        sec
        sbc py
        sta t1          ; south of you
        lda facing
        lsr
        bcs .side
        lda t1          ; north or south
        ldy t0
        bcc .sign
.side   lda t0          ; east or west
        ldy t1
.sign   sty t2
        ; A: how far that way. Ahead is minus for north and west. Sideways is minus for south and west
        ldy facing
        beq .turned
        cpy #3
        bne .ahead2
.turned eor #$FF
        clc
        adc #1
.ahead2 sta t1
        lda t2
        cpy #2
        bcc .right2
        eor #$FF
        clc
        adc #1
.right2 sta t2
        ldy t1
        beq .hid
        bmi .hid
        dey
        cpy limit
        bcs .hid
        clc
        adc t1          ; 0 to twice as far as it is ahead
        bmi .hid
        sta t0
        lda t1
        asl
        cmp t0
        bcc .hid
        lda t0
        clc
        adc First,y
        rts
.hid    lda #$FF
        rts
First   .byte 0, 3, 8, 15

; Scarecrows with a clear square round each, the mawkin a way off, and the key in a pocket
        SUBROUTINE
NewGame jsr BeginBlank
        lda #3
        sta px
        lda #6
        sta py
        lda #0
        sta facing
        sta haskey
        sta sting
        sta nerve
        sta needrel
        sta thick
        lda #SNEAK
        sta beat
        lda #GLOOM+30
        sta gloom
        ldx place
        lda Lasts,x
        sta last
.all    ldx #IT         ; it goes first, as it is the hardest to please
.next   lda #60
        sta t4
.try    jsr Room
        dec t4
        beq .all
        jsr Random
        and #7
        cmp #7
        bcs .try
        sta t0
        jsr Random
        and #7
        beq .try        ; nothing in front of the house
        cmp #6
        bcs .try
        cpx #IT
        bne .any
        cmp #3          ; the mawkin starts in the far half
        bcs .try
.any    sta t1
        txa
        tay
.apart  dey
        bmi .clear2
        lda figx,y
        sec
        sbc t0
        clc
        adc #1
        cmp #3
        bcs .apart
        lda figy,y
        sec
        sbc t1
        clc
        adc #1
        cmp #3
        bcs .apart
        bcc .try
.clear2 lda t0
        sta figx,x
        lda t1
        sta figy,x
        inx
        cpx last
        bcc .next
        beq .next
.whose  jsr Random      ; anyone's pocket but its own
        and #7
        beq .whose
        cmp last
        beq .his
        bcs .whose
.his    sta keyfig
        jmp EndBlank
Lasts   .byte 4, 6

        SUBROUTINE
Random  lda rnd+1       ; a 16-bit shift register: a new number every time it is asked
        lsr
        rol rnd
        bcc .r
        eor #$B4
.r      sta rnd+1
        eor rnd
        rts

; The stick, while your eyes are open
        SUBROUTINE
Stick   lda moveT
        beq .may
        dec moveT
        rts
.may    lda SWCHA
        and #$F0
        cmp #$F0
        beq .none
        ldx #PACE
        stx moveT
        ldx facing
        asl
        bcc .right
        asl
        bcc .left
        asl
        bcc .down
        jmp .ahead      ; up
.right  inx
        bcc .turn       ; always
.left   dex
.turn   txa
        and #3
        sta facing
.seen   lda #1
        sta todo
.none   rts
.down   inx             ; a step back, still looking the same way
        inx
.ahead  txa
        and #3
        tax
        lda px
        clc
        adc StepX,x
        sta t0
        lda py
        clc
        adc StepY,x
        sta t1
        ldx #IT         ; walk into the mawkin and it has you
        jsr At
        beq .taken
        jsr Blocked
        bcc .free
        bmi .edge
        stx t4
        lda #2
        bne .do
.free   lda t0
        sta px
        lda t1
        sta py
        bpl .seen       ; always
.taken  lda #3
        bne .do
.edge   lda py          ; the edge of the field. The house is past the middle of the north side
        ora facing
        bne .bump
        lda px
        cmp #3
        bne .bump
        lda haskey
        beq .bump
        lda #4
.do     sta todo
        rts
.bump   lda #1
        sta AUDC0
        lda #30
        sta AUDF0
        lda #12
        sta AUDV0
        sta pulse
        rts

; Your eyes are open, and this is under every picture: it creeps, your lids come down, your heart, the stick
        SUBROUTINE
Watch lda #0
        sta todo
        ldx #IT         ; under the picture: is it out of sight? Then it may creep
        jsr Seen
        bpl .frozen
        dec beat
        bne .frozen
        lda #SNEAK
        sta beat
        ldx #IT
        jsr Near
        cmp #1
        beq .frozen     ; it only takes you in the dark
        lda figx
        pha
        lda figy
        pha
        jsr Creep
        ldx #IT
        jsr Seen
        bmi .crept
        pla             ; that would have been in plain sight: it stays where it was
        sta figy
        pla
        sta figx
        jmp .frozen
.crept  pla
        pla
.frozen lda frame
        lsr
        bcc .lids
        inc sting
.lids   lda sting       ; your lids come down as they sting
        sec
        sbc #STING-66
        bcs .heavy
        lda #0
.heavy  lsr
        cmp lid
        bcs .setlid
        lda lid         ; and go up when you open them
        sbc #7
        bcs .setlid
        lda #0
.setlid sta lid
        jsr Heart
        jmp Stick

; Which picture of the ground you see. A is its number, X the slice its run starts at
        SUBROUTINE
Ground  ldx place
        bne .corn
        ldx #4          ; you can see four squares, or two in the mist
        lda thick
        beq .clear3
        ldx #2
.clear3 stx limit
        ldx #GROUND
        ldy facing      ; 49 to the north, 7 each to the other sides
        bne .other
        lda py
        asl
        asl
        asl
        sec
        sbc py
        clc
        adc px
        rts
.other  dey
        beq .east
        dey
        beq .south
        lda #63
        clc
        adc px
        rts
.east   lda #55
        sec
        sbc px
        rts
.south  lda #62
        sec
        sbc py
        rts
.corn   stx limit       ; one square
        ldx #CORN
        ldy facing
        tya
        lsr
        lda py
        bcc .along
        lda px
.along  cmp EdgeAt,y
        beq .fence
        lda px          ; two pictures each way, so that every step looks like one
        eor py
        lsr
        tya
        rol
        rts
.fence  tya
        beq .gate
        clc
        adc #11
        rts
.gate   ldy px
        lda GateAt,y
        rts
EdgeAt  .byte 0, 6, 6, 0
GateAt  .byte 8, 8, 11, 10, 9, 8, 8

; On the title and on the picture of a place: left, right or SELECT goes to the next. X: 1 if so
        SUBROUTINE
Choose  ldx #0
        lda SWCHA
        cmp #$C0
        bcc .pushed
        lda SWCHB
        and #2
        beq .pushed
        stx moveT
        rts
.pushed lda moveT       ; once for each push
        bne .same
        lda place
        eor #1
        sta place
        inx
.same   rts

; Eyes shut, they recover
        SUBROUTINE
Rest    lda sting
        sec
        sbc #3
        bcs .rested
        lda #0
.rested sta sting
        lda shutT
        bmi .long
        inc shutT
.long   rts

; C clear if you can open your eyes
        SUBROUTINE
CanOpen lda needrel
        bne .cannot
        lda shutT
        cmp #BLINK
        bcc .cannot
        lda sting
        cmp #STING/2
        rts
.cannot sec
        rts

; Two knocks, quicker as your eyes sting
        SUBROUTINE
Heart   lda #6
        sta AUDC0
        lda #30
        sta AUDF0
        inc pulse
        lda sting
        lsr
        lsr
        sta t0
        lda #64
        sec
        sbc t0
        cmp pulse
        bcs .beats
        lda #0
        sta pulse
.beats  ldx #0
        lda pulse
        cmp #4
        bcc .knock
        cmp #11
        bcc .quiet
        cmp #14
        bcs .quiet
.knock  ldx #9
.quiet  stx AUDV0
        rts

        ECHO "Rules left:", $F800-*
        ORG $F800
        SUBROUTINE
Start   sei
        cld
        ldx #$FF
        txs
        lda #0
        ldx #$40
.clear  sta $00,x
        inx
        bne .clear
        sta RAMBANK     ; 85 3E A9 00: how emulators know a 3E cartridge
        lda #0
        sta SLICE
        lda #2
        sta VBLANK
        lda #1
        sta VDELP0      ; the left sprite changes when the right one does
        lda #$A5
        sta rnd

; ---------------------------------------------------------------- the title
        SUBROUTINE
Title   ldx #$FF
        txs
        lda place
        asl
        asl
        jsr Still       ; 0 the title, 4 the corn
        lda #1          ; the stick has to be let go before it counts
        sta moveT
.wait   jsr Look
        jsr Wind
        lda lid
        beq .opened
        dec lid
.opened RULES
        jsr Choose
        jsr EndLook
        dex
        beq Title
        lda INPT4
        bpl .down
        lda #0          ; let go: the next press counts
        sta needrel
        beq .wait
.down   lda needrel
        bne .wait

Begin   lda frame       ; when you pressed fire decides the field
        sta rnd+1
        eor rnd
        ora #1
        sta rnd
        RULES
        jsr NewGame
        jmp Shut

; ---------------------------------------------------------------- eyes shut
        SUBROUTINE
Shut    lda #0
        sta shutT
        sta warn
        lda #HUSH
        sta chime
        SUBROUTINE
ShutOn  jsr BeginBlank
        jsr Wind
        RULES
        jsr Rest
        lda INPT4
        bpl .held
        lda #0
        sta needrel
        beq .stay
.held   jsr CanOpen
        bcs .stay
        jmp Open
.stay   dec gloom
        beq .move
        dec chime
        beq .clink
        jsr EndBlank
        jmp ShutOn
.clink  lda #CHIME
        sta chime
        jsr KeySound    ; X: how it sounds from here. $FF once you have it
        lda #99
        cpx #0
        bpl .play
        jsr EndBlank
        jmp ShutOn
.move   lda #GLOOM
        sta gloom
        ldx #IT
        jsr Near        ; is it beside you?
        cmp #1
        beq .beside
        lda #0
        sta nerve
        sta warn
        jsr Creep
        jsr StepSound
        lda #99
        bne .play
.beside ldy nerve
        lda warn
        bne Caught
        cpy #3
        bcs Caught
        inc nerve
        inc warn
        lda #14
        sta gloom
        lda Patience,y  ; it breathes. Less of it each time you look and shut them again
        ldx #3
.play   jsr Clip
        jmp ShutOn

Patience .byte 93, 50, 22

; ---------------------------------------------------------------- it has you
        SUBROUTINE
Caught  jsr EndBlank
        lda #0
        sta AUDV1
        ldx #30         ; nothing at all, for half a second
        jsr Dark
        lda #2
        jsr Still
        lda #8
        sta AUDC0
        sta AUDC1
        lda #15
        sta AUDV0
        sta AUDV1
        ldx #75
.stare  txa
        pha
        and #7
        ora #8
        sta AUDF0
        eor #$1F
        sta AUDF1
        jsr Look
        lda lid
        sec
        sbc #9
        bcs .in
        lda #0
.in     sta lid
        jsr EndLook
        pla
        tax
        dex
        bne .stare
        stx AUDV0
        stx AUDV1
        ldx #40
        jsr Dark
        jsr BeginBlank
        ldx #3          ; and then its breath
        lda #99
        sta needrel
        jsr Clip
        ldx #40
        jsr Dark
        SUBROUTINE
Again   lda #$FF
        sta needrel
        jmp Title

; ---------------------------------------------------------------- eyes open
        SUBROUTINE
Open    lda #0
        sta AUDV1
        sta AUDV0
        sta warn
        lda #46
        sta lid
        lda #12
        sta moveT
        RULES
        jsr Mist
        jsr EndBlank
.again  jsr Compose
.on     jsr Look
        RULES
        jsr Watch
        ldx #0
        lda INPT4
        bmi .shut
        ldx #$FF
        lda sting
        cmp #STING
        bcs .shut
        jsr EndLook
        ldx todo        ; 0 go on, 1 the view has changed, 2 and over: something happened
        beq .on
        dex
        beq .again
        dex
        beq .search
        dex
        beq .walkin
        jmp Won
.shut   stx needrel
        jsr EndLook
        lda #0
        sta AUDV0
        jmp Shut
.search jmp Search
.walkin jsr BeginBlank
        jmp Caught

; Your hands are in its pockets, and to do that you have to look away
        SUBROUTINE
Search  lda #0
        sta AUDV0
        lda t4          ; whose pocket
        pha
        jsr BeginBlank
        RULES
        jsr Rummage
        ldx #4
        lda #99
        sta needrel
        jsr Clip
        pla
        cmp keyfig
        bne .no
        lda haskey
        bne .no
        inc haskey
        jsr BeginBlank
        ldx #5
        lda #99
        jsr Clip
        lda #1
        ldy #80
        jsr Show
.no     jmp Shut

        SUBROUTINE
Won     lda #0
        sta AUDV0
        ldx #30
        jsr Dark
        lda place
        bne .away
        lda #3          ; you got in
        ldy #240
        jsr Show
        ldx #40
        jsr Dark
        jsr BeginBlank
        ldx #0
        lda #99
        sta needrel
        jsr Clip
        lda #5          ; so did it. On to the corn
        bne .last
.away   lda #6
.last   ldy #240
        jsr Show
        jsr BeginBlank
        lda place
        eor #1
        sta place
        jsr EndBlank
        jmp Again

; Still picture A for Y frames
        SUBROUTINE
Show    sty t4
        jsr Still
.show   jsr Look
        lda lid
        sec
        sbc #2
        bcs .in
        lda #0
.in     sta lid
        jsr EndLook
        dec t4
        bne .show
        rts

; ---------------------------------------------------------------- the console's own sounds
        SUBROUTINE
Wind    lda #8
        sta AUDC1
        lda frame
        and #15
        bne .same
        RULES
        jsr Random
        and #3
        adc #23
        sta AUDF1
        jsr Random
        and #1
        adc #1
        sta AUDV1
.same   rts

; ---------------------------------------------------------------- frames
; A frame with no picture. BeginBlank to EndBlank is 262 lines, with about 18,000 cycles for work
        SUBROUTINE
BeginBlank
        lda #2
        sta VBLANK
        sta WSYNC
        sta VSYNC
        inc frame
        sta WSYNC
        sta WSYNC
        lda #0
        sta WSYNC
        sta VSYNC
        lda #18
        sta T1024T
        rts
        SUBROUTINE
EndBlank
.t      lda INTIM
        bne .t
        ldx #29
.l      sta WSYNC
        dex
        bne .l
Reset   lda SWCHB       ; RESET goes back to the title
        lsr
        bcs .no2
        lda #0
        sta AUDV0
        sta place
        jmp Again
.no2    rts
; Is there time for another 4,000 cycles of work? If not, on to the next frame
        SUBROUTINE
Room    lda INTIM
        cmp #5
        bcs .room
        stx t3
        jsr EndBlank
        jsr BeginBlank
        ldx t3
.room   rts
; X frames of nothing
        SUBROUTINE
Dark    stx t4
.dark   jsr BeginBlank
        jsr EndBlank
        dec t4          ; not on the stack: what comes next has to begin in the line this ends in
        bne .dark
        rts

; ---------------------------------------------------------------- recorded sound
; Plays clip X for A frames at most. A sample goes to the volume every second line, 131 a frame,
; two to a byte. Called with a blank frame begun, and it ends that first. Nothing here waits on a timer: every line is counted. Stops if you open your eyes
        SUBROUTINE
Clip    cmp ClipFrames,x
        bcc .short
        lda ClipFrames,x
.short  sta left
        lda ClipSlice,x
        sta slot
        sta SLICE
        lda ClipLo,x
        sta ptr
        lda ClipHi,x
        sta ptr+1
        lda #0
        sta AUDC0
        sta nxt
        sta half
        lda #31
        sta part
        jsr EndBlank
.frame  sta WSYNC       ; line 0
        lda nxt
        sta AUDV0
        lda #2
        sta VSYNC
        jsr Sample
        sta WSYNC
        jsr Tick        ; line 2
        sta WSYNC
        lda #0          ; line 3
        sta VSYNC
        inc frame
        ldx #129
.lines  jsr Tick
        sta WSYNC
        dex
        bne .lines
        dec left        ; in the last line of the frame
        beq .done
        dec part
        beq .slice
        lda needrel
        bne .frame
        lda INPT4
        bmi .frame
        lda shutT
        cmp #BLINK
        bcc .frame
.done   lda #0          ; the next frame has to begin before this line ends, so no more than this
        sta AUDV0
        rts
.slice  inc slot
        lda slot
        sta SLICE
        lda #0
        sta ptr
        sta half
        lda #$F0
        sta ptr+1
        lda #31
        sta part
        jmp .frame

        SUBROUTINE
Tick    sta WSYNC
        lda nxt
        sta AUDV0
        SUBROUTINE
Sample  lda half
        eor #$80
        sta half
        bpl .second
        ldy #0
        lda (ptr),y
        sta byte
        inc ptr
        bne .p
        inc ptr+1
.p      lsr
        lsr
        lsr
        lsr
        sta nxt
        rts
.second lda byte
        and #15
        sta nxt
        rts

; ---------------------------------------------------------------- putting the view together
; Unpacks a strip, 96 rows of one byte, into column A of the view. mode 0 replaces, $80 adds, $40 cuts out.
; src is the strip's place in the list of pictures (slice LIST), and it moves on to the next one. A place is two
; bytes: 5 bits of slice, then 11 bits of where in it. 0 is the empty strip, which costs no time to add or cut.
; A strip is three pieces of 32 rows, each unpacked to buf from its top row down. In a piece, a byte says where
; to stop, 31 to 0. With $80 on it, the next byte fills all those rows; if not, they have a byte each.
; tools/build.py packs them, and stops if one would take too long: there is time for 4,000 cycles
        SUBROUTINE
Column  tay
        jsr Room
        lda ColLo,y
        sta dst
        sta dstw
        lda ColHi,y
        sta dst+1
        ora #4
        sta dstw+1
        lda #LIST
        sta SLICE
        ldy #0
        lda (src),y
        sta pack
        iny
        lda (src),y
        tax
        lda src
        clc
        adc #2
        sta src
        bcc .same
        inc src+1
.same   txa
        ora pack
        bne .some
        lda mode
        beq .some
        rts
.some   txa
        lsr
        lsr
        lsr
        sta slot
        txa
        and #7
        ora #$F0
        sta pack+1
        lda #3
        sta t0
        ldy #0
.piece  lda slot
        sta SLICE
        ldx #32
.op     lda (pack),y
        iny
        cmp #$80        ; C: a run
        and #$7F
        sta t1
        lda (pack),y
        bcc .each
.run    sta buf-1,x
        dex
        cpx t1
        bne .run
        iny
        txa
        bne .op
        beq .copy
.each   sta buf-1,x
        iny
        lda (pack),y
        dex
        cpx t1
        bne .each
        txa
        bne .op
.copy   sty t2
        sta RAMBANK     ; any number: there is only one bank in use, and more RAM than that on none
        lda #0
        sta RAMBANK
        ldy #31
        bit mode
        bmi .add
        bvs .cut
.put    lda buf,y
        sta (dstw),y
        dey
        bpl .put
        bmi .moved
.add    lda buf,y
        ora (dst),y
        sta (dstw),y
        dey
        bpl .add
        bmi .moved
.cut    lda buf,y
        eor #$FF
        and (dst),y
        sta (dstw),y
        dey
        bpl .cut
.moved  lda dst
        clc
        adc #32
        sta dst
        sta dstw
        bcc .b
        inc dst+1
        inc dstw+1
.b      ldy t2
        dec t0
        bne .piece
        rts
ColLo   .byte <VIEW, <(VIEW+96), <(VIEW+192), <(VIEW+288), <(VIEW+384), <(VIEW+480), <(VIEW+576), <(VIEW+672), <INK, <PAPER
ColHi   .byte >VIEW, >(VIEW+96), >(VIEW+192), >(VIEW+288), >(VIEW+384), >(VIEW+480), >(VIEW+576), >(VIEW+672), >INK, >PAPER

; src for picture A of a run that starts at number X: twelve bytes each in the list
        SUBROUTINE
Picture stx src
        clc
        adc src
        ldx #0
        stx src+1
        asl
        rol src+1
        asl
        rol src+1
        sta src         ; four times, and then three times that
        asl
        tay
        lda src+1
        rol
        tax
        tya
        clc
        adc src
        sta src
        txa
        adc src+1
        ora #$F0
        sta src+1
        rts

; The two columns of the sprites, emptied
        SUBROUTINE
NoSprite
        jsr Room
        lda #0
        sta RAMBANK
        ldx #0
.e2     sta WRITE+576,x
        inx
        cpx #192
        bne .e2
        rts

; A whole picture: 0 the title, 1 the key, 2 the face, 3 indoors, 4 the corn, 5 indoors again, 6 the gate
        SUBROUTINE
Still   pha
        jsr BeginBlank
        lda #0
        sta mode
        lda #46         ; behind closed eyes
        sta lid
        lda #$F0
        sta src+1
        pla
        asl
        asl
        asl
        asl
        adc #STILLS     ; sixteen bytes each in the list
        sta src
        ldx #0
.cols   txa
        pha
        lda StillCol,x
        jsr Column
        pla
        tax
        inx
        cpx #8
        bne .cols
        jsr NoSprite
        jmp EndBlank
StillCol .byte 0, 1, 2, 3, 4, 5, 8, 9

; What you can see from where you stand
        SUBROUTINE
Compose jsr BeginBlank
        RULES
        lda #0
        sta mode
        jsr Ground
        jsr Picture
        lda #0
.g      pha
        jsr Column
        pla
        clc
        adc #1
        cmp #6
        bne .g
        ldx #SKYCORN
        lda place
        bne .sky
        ldx #SKYMIST
        lda thick
        bne .sky
        ldx #SKY
.sky    stx src
        lda #$F0
        sta src+1
        lda #8
        jsr Column
        lda #9
        jsr Column
        jsr NoSprite

        jsr Room
        lda #$FF        ; who is in view, and who is nearest?
        sta near
        RULES
        ldx last
.who    jsr Seen
        sta vis,x
        cmp near
        bcs .far
        sta near
.far    dex
        bpl .who

        lda #$80        ; black shapes against the mist, or holes in the corn
        ldx place
        beq .shapes
        lsr
.shapes sta mode
        ldx last
.draw   jsr Room
        stx t4
        lda vis,x
        bmi .skip
        cmp near
        bne .whole
        cmp #8
        bcs .whole
        adc #24         ; the nearest: arms now, and sprites for the rest
.whole  tay
        tya
        ldx #FIGS
        jsr Picture
        lda #0
.c      pha
        jsr Column
        pla
        clc
        adc #1
        cmp #6
        bne .c
.skip   ldx t4
        dex
        bpl .draw

        lda near
        cmp #8
        bcs .nodet
        lda #0
        sta mode
        ldx #NEAREST    ; one square away
        lda near
        cmp #3
        bcc .size
        ldx #NEARER
.size   stx src
        lda #$F0
        sta src+1
        lda #6
        jsr Column
        lda #7
        jsr Column
        jsr Room
        ldx near        ; put the sprites in place
        ldy #5          ; twice as wide
        lda #8*2
        cpx #3
        bcc .w
        ldy #0
        lda #8
.w      sty NUSIZ0
        sty NUSIZ1
        clc
        adc DetailX,x
        pha
        lda DetailX,x
        ldx #0
        jsr Place
        pla
        ldx #1
        jsr Place
        sta WSYNC
        sta HMOVE
        lda #0
        sta RAMBANK
        lda thick       ; in the mist it is as grey as the rest
        beq .black
        lda #2
.black  sta COLUP0
        sta COLUP1
        ora place
        bne .nodet      ; and out of it, its arms are black. In the corn they are already
        ldy #65-47
        ldx #47
        lda near
        cmp #3
        bcc .arms
        ldy #54-45
        ldx #45
.arms   lda #0
.a2     sta WRITE+8*ROWS,x
        inx
        dey
        bpl .a2
.nodet  jmp EndBlank

        SUBROUTINE
Place   sec
        sta WSYNC
.d15    sbc #15
        bcs .d15
        eor #7
        asl
        asl
        asl
        asl
        sta HMP0,x
        sta RESP0,x
        rts

; ---------------------------------------------------------------- the picture
; One frame: the view, between your eyelids. It leaves with 30 lines to go, for the rules to use.
; Whoever calls it calls EndLook next
        SUBROUTINE
Look    lda #2
        sta WSYNC
        sta VSYNC
        inc frame
        sta WSYNC
        sta WSYNC
        lda #0
        sta WSYNC
        sta VSYNC
        sta RAMBANK
        ldx #36
.above  sta WSYNC
        dex
        bne .above
        ldx lid
        beq .up
.upper  sta WSYNC
        sta WSYNC
        dex
        bne .upper
.up     ldx lid
        dex
        stx t0          ; the row to stop at
        lda #ROWS-1
        sec
        sbc lid
        tay
        lda VIEW+576,y
        sta GRP0
        lda VIEW+672,y
        sta GRP1
        ldx #0
        stx VBLANK
        ldx INK,y
        lda PAPER,y
        jmp Row

        align 256
; Two lines. The blocks have to be written again on each, as the left half is not the right.
; Some loads cross a page, which makes them a cycle late, and there is room for that
        SUBROUTINE
Row     sta WSYNC
        sta COLUBK      ; 3
        stx COLUPF      ; 6
        lda VIEW,y
        sta PF0         ; 13
        lda VIEW+96,y
        sta PF1         ; 20
        lda VIEW+192,y
        sta PF2         ; 27
        lda VIEW+288,y
        sta PF0         ; 34: the left PF0 has gone by at 28
        lda VIEW+384,y
        sta PF1         ; 41: PF1 at 39
        nop
        lda VIEW+480,y
        sta PF2         ; 50: PF2 at 49, and it comes round at 65
        ldx INK-1,y     ; the next row's
        lda VIEW+576-1,y
        sta GRP0        ; not seen until GRP1 is written
        sta WSYNC
        nop
        nop
        nop
        lda VIEW,y
        sta PF0
        lda VIEW+96,y
        sta PF1
        lda VIEW+192,y
        sta PF2
        lda VIEW+288,y
        sta PF0
        lda VIEW+384,y
        sta PF1
        nop
        lda VIEW+480,y
        sta PF2         ; 50
        lda VIEW+672-1,y
        sta GRP1        ; 57
        lda PAPER-1,y
        dey
        cpy t0
        bne Row         ; 69, and up to 3 more for pages crossed
        lda #2
        sta WSYNC
        sta VBLANK
        ldx lid
        beq .down
.lower  sta WSYNC
        sta WSYNC
        dex
        bne .lower
.down   lda #0
        sta PF0
        sta PF1
        sta PF2
        sta GRP0
        sta GRP1
        sta COLUBK
        lda #34         ; at cycle 30 or so, which is what makes it 262
        sta TIM64T
        rts

        SUBROUTINE
EndLook lda INTIM
        bne EndLook
        sta WSYNC
        jmp Reset

        INCLUDE "tables.inc"
        ECHO "ROM left:", $FFFA-*
        ORG $FFFA
        .word Start, Start, Start
