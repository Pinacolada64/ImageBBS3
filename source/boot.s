#import "equat.s"

* = $02a7 "boot.prg"

// the boot program!

// BBS serial number, shown under the copyright message at logon as
// "S# A0001": the prefix letter (PETSCII), then 0-9999 as four digits.
// boot.prg stores them at bsnpre/bsnval.
.const serial_prefix = $c1 // "A"
.const serial_number = 1

// BBS serial number (set by boot.prg)
.label bsnpre = $02fd // prefix letter
.label bsnval = $02fe // number, lo/hi

// put back correct basic main loop address

boot:
		lda #<$a483
		sta $302
		lda #>$a483
		sta $303

// our screen colors

		lda #$00
		sta $d020
		sta $d021
		lda #clear_screen
		jsr $e716

// kernal messages off

		lda #$00
		jsr $ff90

// load the ml

		lda #fileend - file
		ldx #<file
		ldy #>file
		jsr $ffbd
		lda #1
		sta $b9
		lda #0
		jsr $ffd5

// run it

		jsr $a533
		lda #0
		jsr $a871
		jmp $a7ae

// the filename for the ml file

file:
		.encoding "petscii_mixed"
		.text "image " + version_number
fileend:

		.fill $02fd - *, 0  // leave three bytes for serial #

// BBS serial number
// .label bsnpre = $02fd // prefix letter
// .label bsnval = $02fe // number, lo/hi

		.byte serial_prefix	// serial number prefix letter
		.word serial_number	// serial number, lo/hi bytes

// the boot vector

		.word $e38b, boot
