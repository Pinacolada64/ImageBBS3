# TODO list

- Improve loading time of sub.* modules at startup. The normal call to load a sub.* file pushes the file on a "module stack," and when the newly-loaded sub.* file is done, it is popped off the stack, reloading the sub.* file previously in RAM, but only when one sub.* file has loaded another: at startup nothing is reloaded that way, so `im 110` wouldn't help there. The one module loaded twice at startup was `sub.modem` (`sub.info` replaced it in memory); `i/lo.idle` now calls `sub.info` first (10/13/2026). See "Speed" below for what's left.

- Move RTC read/set methods in `sub.clocks` or some such similarly-named module. Add a i.IM/RTC module that uses this. I could add a method for reading/setting via the Dallas Semiconductor RTC which is emulated in VICE.
  - [x] `core/sub.clocks.lbl`, including the DS12C887 (see the follow-ups below)
  - [ ] the i.IM/RTC module

- fix directory sorting in i/MM.ud-sort (if the directory uses structs)
- `tools/detok.sh`: a module that jumps into its loader's lines (an `i/` sub-module into `i.SB`'s 3000s, as `i/MM.sb-post` does) can't be imported: `3_0-preface.lbl` names only `im`'s lines, so C64List writes the others back as `[3010]` and the rebuild check fails. Write those as `{$33}nnn` (the first digit as a raw byte, which C64List leaves alone), as `core/i_MM.sb-post.lbl` was imported by hand (11/10/2026) and as Image-128's modules do


- move copies of file reader/directory functions in i.SF, i.CP.v3.1, who knows where else, into `sub.sysdos`

## SETUP: `i/su.config` redesign

Goal: a more organized setup, where you don't have to remember which drives
are online. Much of this may carry over to Image 128: see also
[Image-128 issue #1](https://github.com/Pinacolada64/Image-128/issues/1),
"Create a more comprehensive sysop setup experience", whose ideas are
included below.

> **Ordering matters:** `i/su.config` loads `sub.*` modules from Image
> drive 5, which a new setup doesn't assign until Part III. So set up the
> drives first: then modules (`sub.sysdos`, `sub.clocks`) can be used during
> setup.

### 1. Setup flow

- [ ] **Menu-driven setup** (`TODO: make menu-driven` in the code): a main
  menu of the parts, each marked ✓ when done, which can be revisited; a
  review screen before any files are written.
- [ ] The highlight bar routine from `i.t`'s phone book might be good for
  these menus (or "`++ 2`").
- [ ] Today, a wrong answer can't be corrected without rebooting. Say "You
  can change answers later" (and where: `IM`); perhaps use IM's menus to ask
  the questions in the first place.
- [ ] **Reorder the parts:** Drives → Clock → Sysop → BBS information.
- [ ] **Yes/No confirmations** for the Convert option and option 4.
- [ ] **"Hit Esc to retry"** when `d.data` isn't found (code TODO).
- [ ] **Safer 2.0 conversion:** confirm before scratching `e.loginmods`,
  `e.maintmods`, `e.menu*` and `d.GF*` (code FIXME).

### 2. Drives (Part III)

- [ ] **A numbered menu** instead of asking every question, then
  "Is the above information correct (Y/N)?" and starting over on No:

  ```
  1) System Disk......:  8,0
  2) E-Mail Disk......:  8,0
  3) Etcetera Disk....:  8,0
  4) Directory Disk...:  8,0
  5) Modules Disk.....:  9,0
  6) User Disk........: 10,0

  Enter the number to change, or hit Return if the above information is correct:
  ```

- [ ] **Scan the bus first**, as TADA's drive picker does: check devices
  8-30 with `open 15,d,15:close 15:if st` (the check `im` line 353 and
  `sub.clocks` use), and list what's online, so a drive can be picked from
  the list instead of typed from memory.
  - [ ] Optionally name each drive's model with an `M-R` of its ROM, as
    TADA's `drive_id.asm` does: `$E5BB` (1541/1571), `$A6DF` (1581). CMD
    drives and SD2IEC need another way (their status message?).
- [ ] **`$` at a Device/Drive prompt:** show a directory (`sub.sysdos`,
  `im=2`: pattern, block and file totals, "Another?").
- [ ] **`@` at a Device/Drive prompt:** send a DOS command (`sub.sysdos`,
  `im=1`), _e.g._ `cp3` to change CMD partition, `cd:` on SD2IEC. It already
  asks before `n` (format) or `s` (scratch).
- [ ] **Check each assignment:** the device is there, the drive/partition
  answers, and show its blocks free.
- [ ] `sub.sysdos` also loads from drive 5: assign that first, or load it
  from the boot device during setup.
- [ ] Ask whether a Lt. Kernal hard drive is used.
- [ ] Copy the system files to the chosen drives/partitions with
  `++ copier`.

### 3. Clock (Part II)

- [x] Choose any of the `sub.clocks` methods (manual, CMD, Lt. Kernal,
  DS12C887, Ultimate, TeensyROM, last AutoMaint date), including the
  DS12C887 at `$D500` that VICE emulates (Image-128 #1).
- [ ] Once the drives are known, try the chosen method with `sub.clocks` and
  show the time before going on.

### 4. Modem

- [ ] Set up the modem during setup: choose a `nimodem.dat` profile (_e.g._
  "tcpser (VICE)") or a telnet bridge.
- [ ] A configurable Hayes escape character, saved in `e.modem`.

### 5. BBS information (Part IV)

- [ ] **Ask for the BBS time zone during setup.** It isn't set now, so the
  time shows as "`<time> ^`" until the sysop sets it later (`tz$`, `e.data`
  record 45).
- [ ] **Time zone list: add `?=Re-list`.** There are about 15 time zones;
  with the screen mask on and the More prompt off, the list scrolls off the
  top of the screen and can't be shown again. (`sub.param2` also has a TODO
  for an `L=List` option for time zones.)
- [ ] Prime Time.
- [ ] Menus: text or graphic menu mode; lightbar options.
- [ ] Consider X-Tec's mod: e-mail address instead of phone number.
- [ ] Add user 1 (the sysop) to the QuickList (instant login).

### 6. Fixes

- [ ] Access group 9 is named "Group 10" (the loop variable + 1): it should
  be "Sysop" (code FIXME).
- [ ] Keep the copyright year in one place (code TODOs; "(c) 2019 NISSA BBS
  Software" [which is redundant] around line 4266).
- [ ] Remove the old CMD/Lt. Kernal clock code (after `TODO: move "get time
  from cmd device" to sub.clocks`).
- [ ] **The sysop's screen height is wrong after setup:** on the first login
  to the sysop account, "More (Y/N)?" is asked after every line of a login
  file, as if the screen were 1 line high. Setup writes the user record's
  line length and screen height as one number, `40+24*256` (6184); find
  where login reads it back (`ll%` and `mp%`). `i/ED-pina-mod` has a TODO
  to "encode screen height/width like this: `ll%+mp%*256`", which suggests
  the reading side doesn't decode it that way yet.

### 7. Tidying

- [ ] One subroutine for the `Creating "<file>"...` / `Done!` messages.
- [ ] Log the setup messages to `e.log` (code TODO).
- [ ] Clear whole screen lines: can `&,69,0,<line>,"{40 spaces}"` do it? The
  screen line link needs clearing too.
- [ ] AutoMaint: Log more actions to disk, capture elapsed time of tasks using mn%

sub.display:

- [ ] 'PRIME' display should be in column 39, not 26, IMHO.
- [ ] Trim e-mail address to 20 characters so it doesn't overflow its place in the screen mask.

### 8. Random Fixes

IM/lightbar:

- [ ] "NN" (typo of "N", "next page") quits unceremoniously.
- [ ] If lightbar defaults have *changed*, apply checkmarks to lightbar after saving them.
Applying Left "Alt" and not seeing the last 10 callers color change after quitting is frustrating.

- [ ] Right "Trb": checked: enable border color changes on errors. unchecked: don't.
- [ ] i.lo.im loads a *copy* of IM, when it could (probably) load i.IM instead. Waste of disk space.

### 9. Image 128

- [ ] Keep the bus scan and the `$`/`@` handling in `sub.*` modules, not in
  `i/su.config`, so a 128 version can share them.

## `sub.clocks` follow-ups

- [x] **`Trc` right** ("Time: Reset Clock"), run every few hours by the
  default alarm trigger `At1`: `i/lo.idle` 4500 re-read only a CMD device's
  clock itself. It calls `sub.clocks` `im=10` now (the method saved in
  `e.data` record 37, quietly, and nothing for manual) (10/14/2026).
- [x] **`im` at boot:** sets the clock with `sub.clocks` (`im=10`, the method
  in record 37, quietly; manual doesn't load it), instead of lines 3155-3156,
  3170-3184 and 3348-3366, which only knew CMD and Lt. Kernal (10/14/2026).
- [x] **`i.IM` K (Set Time):** a menu using `sub.clocks`: set the clock with
  the saved method (`im=0`), set it by hand (`im=1`; unanswered for 5
  minutes, it gives up and leaves the clock alone), or choose another method
  (`im=8`). The idle screen's 1) Set Time (`i/lo.misc`) uses the saved method
  (10/13/2026).
- [ ] **Writing hardware clocks:** `sub.clocks` `im=9` writes the BBS time to
  a CMD device (`T-WD`), a DS12C887 or an Ultimate (`SET_TIME` `$27`, also
  `im=16` on its own) (11/17/2026); try the CMD and Ultimate ones on real
  hardware (VICE has neither). The Lt. Kernal can't be written yet (its
  command is unknown here). The TeensyROM can't be written from the BBS
  (11/17/2026, from its firmware source): its TR BASIC I/O handler, the one
  active while the BBS runs, only reads the RTC (`TISet`, `$0c`). Its RTC
  (kept in UTC; the TR's time zone setting, half hours and no DST, applied on
  reading) is set by NTP ("Sync RTC" in the TR menu), by hand on the TR
  menu's Time/RTC settings page, or from a PC with the remote command
  `SetRTCToken` (`$6474`, after FW 0.9), which the TR refuses unless its
  menu is running. A write method needs a set-time command in TR BASIC.
- [ ] Remove the old CMD/Lt. Kernal clock code in `i/su.config` (`im`'s is gone).
- [ ] `IM` N) Base Editors (`i.SM`, Larry's fixed copy from `fixes 231231.d81`):
  remove H) Set Time Dv # and I) Set CMD Clock (`i/SM.cmdclock`); K) Set
  Time covers them now (10/14/2026: not in the repo yet).
- [ ] `i/GF-maint`: a new item starts on the System drive (4202); for Prg
  and Mod items, use the Program drive (`dv%(5)`/`dr%(5)`), where `i.` and
  `i/` modules are. (An item on the wrong drive fails with error 29 at `im`
  line 79.)
- [ ] `i.GF` 3570: the header works the short title out from the library's
  name each time, overwriting the Name set in Maintenance's Z) Misc Info.
- [ ] `docs/changes-31.adoc`: add the GF and `sub.local` fixes; check
  `i/su.config`; then put it in both guides, with "New in 3.1" callouts.
- [ ] Programmer's Reference, `&,62`: its example uses `im`'s old clock code
  (3170, 3184), which is gone; use `sub.clocks`' `sub.set_bbs_clock`.

## Improving Image BBS

Gathered from the TODO/FIXME comments in this repo, the 1.2/2.0 repo
([ImageBBS](https://github.com/Pinacolada64/ImageBBS)) and
[Image-128](https://github.com/Pinacolada64/Image-128) (2026-10-09). The
2.0 repo's `v2/core` modules are mostly older copies of the 3.0 ones, so
only items not already here are listed from it. Locations are
`file:line` at the time of writing.

### Bugs

- [ ] The release's Disk 2 (`master d2 2023-12-31.d81`, Larry's copy, the
  one released) marks `s.main 80`'s six blocks (27/20-27/25) free in its BAM,
  though the file uses them. On a disk copied from it, the next file to grow
  takes them: here `u.config` took 27/20 and 27/23, so `s.main 80` (the
  release notes) and the user file shared two blocks, on the run disk
  (`ImageBBS3-run/data.d81`, repaired 11/02/2026: the entry removed without
  freeing them, Larry's `s.main 80` written anew; backup
  `data.d81.before-smain80`) and on `Ryan Sherwood/master d2 2023-12-31.d81`
  (once used as a live disk: its `s.main 80` holds a `u.config` record,
  personal details included, so don't pass it on as the release). For 3.1:
  a Disk 2 with a correct BAM (a validate of a fresh copy, then
  `diskcheck.py`), and a note for sysops running 3.0 to check theirs with
  Image-128's `tools/diskcheck.py`.
- [ ] `i.t`: file transfers broken ("loads screen mask, but does not transmit
  anything"); hanging up doesn't fix it (`core/i_t.lbl:12`, `:519`).
- [ ] `im`: on an error, a `goto` lands in the middle of a `for...next` loop
  (`core/im.lbl:717`).
- [ ] `i.SB`: line 3248 jumps to a line 3384 that doesn't exist; the `SG`
  case is already handled by 3242 (`core/i.SB.lbl:227`).
- [ ] `i/ED-pina-mod`: a handle is always reported as used by DE23, because
  `gosub 546` overwrites `i` and `a%` (`core/i_ED-pina-mod.lbl:396`).
- [ ] Weekday calculation "returns wrong day in many situations"
  (`core/tests/test-day-of-week.lbl:25`).
- [ ] `+.lo` (2.0): occasional `?illegal quantity` at 3488; linefeeds
  assumed after a failed login (ImageBBS issue #41)
  (`v2/core/plus_lo.lbl:4`, `:536`).
- [ ] ML: "is this a bug? should it be lda?" (`source/mcicm.s:173`);
  strings and cursor left/right (`asm/read.asm:2`).
- [ ] 1.2 ML: a jump into the middle of an instruction
  (`v1.2/source/ml-1_2-y2k.asm:5719`).
- [ ] SwiftLink: a spurious interrupt when DTR is toggled; VICE has an
  RS-232 interrupt pending at startup (`v2/asm/rs232/rs232-swift.asm:139`,
  `:262`).
- [ ] `i/IM.misc`: allow colour `0` to be entered; show the colours in two
  columns (`core/i_IM.misc.lbl:18`, `:23`).
- [ ] `i/MM.subop`: increment both BAR records whether writing or appending
  (`core/i_MM.subop.lbl:15`).
- [ ] `i/lo.on`: the reversed banners "Good <time of day>, <name>!" (line
  4108) and "Xpress Login Active!" (4140) lose the reversed bar after their
  text on a screen wider than 40 columns: `q$` (the margin that centers 40
  columns on a wider screen, `im` 185) is inside the bar, so the text ends
  past column 39 and the closing `{pound}{back arrow}39` (pad to column 39)
  does nothing. "Welcome New User" (4156) isn't reversed, but is centered
  the same way; Image 128 made it a bar too ("Welcome, New User!"). A pad
  from `ll%` won't do here: 3.0's `{pound}{back arrow}nn` (`ctab`,
  `source/mcicm.s`) ignores any column of 40 or more, so build the bar from
  spaces instead, e.g. `left$("{space:78}",n)` before and after the text,
  `n` from `ll%` and the text's length (`core/i_lo.on.lbl`, lines
  4106-4108, 4140, 4156). Image 128 fixed it with `{pound}{back arrow}` from
  `ll%` (its `mtab` pads up to the caller's last column): its
  `modules/i_lo.on.lbl` 4090/4092, branch `lo-on-banners`;
  `tests/standin/banners.bas` there shows the result to aim for (reversed
  from column 1 to `ll%`-2, the text centered).
  11/25/2026 (user): left for a 3.1 ML improvement: make `ctab` pad up to
  the caller's last column, as Image 128's `mtab` does; then the banners
  can use `{pound}{back arrow}` from `ll%` as Image 128's do.
  - [ ] Now, in BASIC (works with 3.0's ML): build each bar from spaces,
    `left$("{space:78}",n)` before and after the text, `n` from `ll%` and
    the text's length, in place of `q$` inside the bar and the closing
    `{pound}{back arrow}39` (`core/i_lo.on.lbl` 4106-4108, 4140; and 4156
    if "Welcome New User" becomes a bar as on Image 128).
  - [ ] 3.1 ML: `ctab` (`source/mcicm.s` 578-594) to pad up to the
    caller's last column. Now `cmp #40 : bcs ctab0` returns at once for any
    column of 40 or more, so `{pound}{back arrow}79` does nothing for an
    80-column caller. Then the banners can end with a tab from `ll%`, as the
    user suggested (12/02/2026):
    `{pound}{back arrow}"+right$("0"+mid$(str$(ll%-1),2),2)`. `ll%-1`, not
    `ll%`: the last column is `ll%-1` (39 for 40 columns; a tab to 40 would
    be ignored, and would lose today's `{pound}{back arrow}39` pad). Check
    `scnpos` (211, the KERNAL's `$d3`), which `ctab` compares with, past
    column 39 too: it counts the local screen's logical line.

### Shared routines (less copy-and-paste)

- [ ] Open a SEQ file to write, or append if it exists (`,s,w` / `,s,a`),
  as one `im` routine (`core/im.lbl:85`, `:106`, `:115`).
- [ ] "Press any key" (`core/i.CP.lbl:176`); Yes/No with a chosen default
  instead of separate `gosub 93`/`95` (`im 128.bas:96`).
- [ ] `Creating "<file>"...` / `Done!` (`core/i_su.config.lbl:94`).
- [ ] Blocks free display (`core/i_lo.idle.lbl:109`).
- [ ] The copyright date in one place (`core/i_su.config.lbl:65`, `:193`,
  `:232`).
- [ ] Clear a whole screen line with `&,69` (`core/i_su.config.lbl:10`,
  `im 128.bas:448`, `:537`).
- [ ] Input with `w$` instead of shuffling `a$` (`core/im.lbl:74`).

### Dead or duplicate code

- [ ] `i/lo.idle`: duplicate of 4042, orphaned code, duplicate writes
  (`core/i_lo.idle-2022.lbl:6`, `:22`, `:28`).
- [ ] `i/lo.idle2`: no longer used. `i/lo.idle` now draws its stats box
  (New Messages in place of Calls/Log) when lightbar flag 55 is checked, and
  `i.lo` always loads `i/lo.idle` (10/13/2026). Leave it off the release disk
  and remove it from existing BBSes once the merged `i/lo.idle` has been
  tried; it's already gone from the run disk.
- [ ] `sub.editor`: an unreferenced line (`core/sub.editor.lbl:115`).
- [ ] `sub.display`: code also in `i/lo.on`; remove it from there
  (`core/sub.display.lbl:166`).
- [ ] `im`: two lines that repeat each other (`core/im.lbl:307`); 4050 is
  never called (`:818`); 2.0's `im.screens` is unreferenced
  (`v2/core/im.lbl:720`).
- [ ] `i.SB`: the duplicate `SG` handler (above), and code moved from
  `sub.comm2` (`core/i.SB.lbl:421`).

### Speed

- [ ] `im` line 110 (load a `sub.*` module without reloading the previous
  one, `core/im.lbl:208`): nothing at boot needs it. `im` 102 only reloads
  when one `sub.*` module has loaded another (`is` > 1); `sub.handles` and
  `sub.info` at boot, and `sub.bar` from `i/lo.idle`, each run with `is`
  going 0 > 1 > 0. The start-up reload that did happen was `sub.modem`,
  pushed out of memory by `sub.info` in `i/lo.idle`; done 10/13/2026 by
  calling `sub.info` first. Most of the boot time is loading about 290
  blocks over the serial bus (`ml` 100, `im` 63, `i/lo.idle` 27, `i.lo`
  20...); a fast loader would help most.
- [ ] ML: swap each module in separately (`source/intro.s:24`, also in
  Image-128).
- [ ] `&,14,2` instead of a `for...next` loop (`core/im.lbl:826`).
- [ ] Read the lightbar help text (`s.lightdefs` into `b$()`) in
  `i/IM.lightbar`'s lightbar editor, not in `i.IM` (`core/i.IM.lbl` 3086-3090),
  which reads all 128 lines for every Lightbar/Alarms (H) choice, Alarms
  included. Done in Image-128 11/02/2026: `i/IM.lightbar` 4090-4094 ("Reading
  Lightbar Help Text...", once while `b$()` is empty), called from 4100; 3100
  already checks `tr%`. A "Changed in 3.1" sidebar for the docs.
- [ ] Lightbar Labels: an editor for the lightbar's 64 labels (`e.lightbar`,
  192 screen codes, `&,7,dv%,8` into the label table), as Image-128 has
  (11/02/2026, ff5b4c9): `i.IM` H gets D Lightbar Labels (Main Menu to E,
  "LightBar Defs" to "Lightbar Defs"), `i/IM.lightbar` 4400-4458. Then a
  "New in 3.1" sidebar in `docs/im-configuration.adoc` (Lightbar/Alarms) and
  `docs/lightbar.adoc`; Image-128's SYSOP_COMMANDS.md has the text. Replaces
  the `todo-lightbar-labels` branch's item (9c705ca: Trb to Dbg, Dsr to DSR,
  Scp to MHz, the labels to change first).
- [ ] The alarm editor (`i/IM.lightbar`, IM H B), as Image-128 fixed it
  11/02/2026 (90dbbe7, 8f74146): `-` enters `--:--` (4252); option 2 goes to
  the Off Time prompt (4244: 4248, not 4250); `--:--` padded to a time's
  width (4004); checkmarks shown with their lightbar labels, e.g. `At1-R`,
  read from `bartbl` (4460-4462, ef095df), in the alarm screen and the list.
  Then drop the NOTE in `docs/lightbar.adoc`'s "Changing an Alarm".
- [ ] Alarms by weekday: a mask in each alarm's spare byte (the checkmark's
  high byte, which `source/irqhn.s`'s alarm loop never reads): bit 0 Sunday
  ... bit 6 Saturday, 0 = every day (as every `e.alarms` has it now); the
  alarm editor gets option 5, Days. As Image-128 does it (its TODO).
- [ ] Alarms by date (day of the month, month): the alarm table runs into
  the date buffer (`$16E0`), so a second table and file; after the weekdays.
- [ ] Alarm resync: an alarm acts only at its exact minute, so one is missed
  when the BBS is off then or the clock jumps over it (a hand-set clock, a
  re-read from a clock chip, DST). After a gap (at boot, and when the clock
  is set), set each active alarm's checkmark if now is inside its window
  (on to off, across midnight too) and clear it otherwise; alarms with no
  off time (`--:--`) keep acting only at their minute. As Image-128's TODO.
- [ ] Small ML clean-ups: `source/modem.s:124`, `source/irqhn.s:607`,
  `source/struct.s:112`, `source/ecs.s:460`.

### Features

- [ ] `i/ED-pina-mod` (user editor) (`core/i_ED-pina-mod.lbl`):
  - [ ] back up/restore the user file to a SEQ file (`:37`);
  - [ ] the weed info routines from 2.0's `+.ED` (`:9`);
  - [ ] X-Tec: a module to check the user file's data (`:41`);
  - [ ] act on a user number after `ED` (`:184`);
  - [ ] access group flags from `e.access` (`:400`); the protocols from
    `s.m.protos` (`:280`, `:383`);
  - [ ] update the alphabetical handle index when a handle changes
    (`:514`, `:516`).
- [ ] **A visual (full-screen) editor: `++ visual`.** Started in Image 2.0
  and never finished ("code for a visual editor, unfinished",
  `v2/docs/sorted-ml-files.txt` in the 1.2 repo).
  - Source: `visual.s` on the 2.0 ML source disk (`20ml-src.d81`); a text
    version is in the 1.2 repo as `v2/asm/tests/visual.asm` (368 lines).
    It assembles to `ml.visual` at `$c000`, run with `&,16`.
  - Test program: `+.test visual ed` (1.2 repo:
    `v2/tests/plus_test visual ed.lbl`, 27/Nov/2017). Ctrl-V shows the
    colour and character of each position typed, Ctrl-X exits; the line
    count is in `$03fe` (not `kk`), the text maybe in `tt$()`. `s.visual`,
    which it reads, is just spaces.
  - Idea: make the existing line-editing keys work visually, _e.g._ Ctrl-D
    deletes the character under the cursor on screen (the keys are listed
    in the 1.2 repo's `v1.2/docs/command-appendix.md`: Ctrl-B, D, I, N, O,
    U, V, W, X).
  - It would also allow putting the cursor on the first line, _e.g._ to
    quote a reply above it (a note in `TODO.txt`).
  - [x] Converted to KickAssembler as `source/visual.s` (built by `make asm`;
    the same bytes as `ml.visual` on `20ml-src.d81`). The `++ visual` on the
    2.0 boot disks is a slightly different build (no `cpx #1` in `crsrpos`).
  - [x] Test program: `core/tests/i.test visual.lbl` (on the test disk, with
    `++ visual`).
  - [x] Fix `visual25`: `ldx #23` then `sta numx` stored the Ctrl-X code (24)
    as the first line number.
  - [x] Set `lines` (`$03fe`) on Ctrl-X: the last line that isn't blank.
  - [x] Letters no longer forced to capitals (the line editor's `case` flag
    is saved and cleared while editing).
  - [x] A key table like the line editor's, with Delete, Insert/Ctrl-I,
    Ctrl-D, Ctrl-B, Ctrl-N, Ctrl-W, and Ctrl-H for a help screen.
  - [x] Pack lines (`pack`): a reverse/colour code only where it changes, no
    colour code for plain spaces, no blanks after the last visible column.
    Used for saving (Ctrl-X), re-showing (Ctrl-V, after Ctrl-H) and
    redrawing after an edit.
  - [ ] Unpack: turn normal strings back into the 3-bytes-per-column form, so
    existing text can be edited. (What about lines longer than 39 columns,
    or with more codes than fit?)
  - [ ] Maybe keep a one-line key reminder on screen (would leave 22 lines).
  - [ ] Home can't be used: `xgetin` swallows it.
- [ ] Login: only allow the options the user has access to
  (`core/i_lo.login.lbl:84`); re-add the `e.idlecmds` feature, and a
  lightbar check to turn off the extra login questions
  (`v2/core/plus_lo.lbl:12`, `:196`).
- [ ] Clocks: a uIEC's CMD-compatible clock (`v2/core/plusslashIM_time.lbl:110`).
  If it answers `t-ra`, `sub.clocks`' CMD method may already work.
- [ ] `i.t`: graphics mode/translation flags for each phone book entry
  (`core/i_t.lbl:14`).
- [ ] SwiftLink/Turbo232 auto-detect (`v2/asm/rs232/rs232.asm:10`).
- [ ] `sdp`: a device/drive prompt (`asm/sdp900705.lbl:9`).
- [ ] Buy a call with credits (`v2/core/plusslashlo_on.lbl:39`).
- [ ] From the 1.2 repo's issues: Zmodem/Ymodem (#51), an archive unpacker
  inside the BBS (#22), VF watchdog files (#12), the BRK handler (#9).

### Image 128

These belong in Image-128 (`im 128.bas`), with the setup ideas in its
issue #1:

- [ ] BASIC 7.0 has statements for things `im` does by hand; using them
  would make the 128 version shorter and easier to read:
  - [ ] `RECORD#lfn,record[,byte]` positions a REL file's pointer, instead
    of sending `"p"` down the command channel (`im` line 1, which also
    waits a tenth of a second with `&,22,1`).
  - [ ] `DOPEN#` (with `,L`_reclen_ to create a REL file), `APPEND#` and
    `DCLOSE#` (`:279`, `:281`); `DCLOSE` alone closes every file on a
    drive.
  - [ ] `DS` and `DS$`: the drive's status, without
    `input#15,e%,e$,t%,s%` (`im` line 5).
  - [ ] `SCRATCH`, `RENAME`, `COPY`, `CONCAT`, `HEADER`, `COLLECT` and
    `DCLEAR`: disk commands without `print#15` (`im` line 19 scratches
    with `print#15,"s"...`).
  - [ ] `DO`...`LOOP` with `WHILE` or `UNTIL` (at either end), and `EXIT`:
    loops without `goto` back to a label.
  - [ ] `IF`...`THEN`...`ELSE`, with `BEGIN`...`BEND` for a `THEN` or
    `ELSE` that runs over several lines.
  - [ ] `TRAP` and `RESUME`, with `ER`, `EL` and `ERR$()`: error handling
    in BASIC (Image has `&,37`/`&,38`, trap on/off, and its error
    handler at line 4000).
  - [ ] `INSTR(a$,b$[,start])`: find a string in a string, instead of a
    `mid$()` loop.
  - [ ] `GETKEY a$` waits for a key; `SLEEP` waits whole seconds (`&,22`
    waits tenths, so it stays).
  - [ ] `PRINT USING` and `PUDEF`: formatted numbers (Image's MCI
    `{pound}#`).
  - [ ] `WINDOW`: a text window, like Image's screen mask (`:484`).
  - [ ] `KEY n,"..."`: function key definitions.
  - [ ] `HEX$()` and `DEC()`: hex conversion.
  - [ ] `POINTER(var)`: a variable's address; `SYS addr,a,x,y` and `RREG`
    pass and read registers, as `&` calls do with _x_ and _y_.
  - [ ] `FAST`/`SLOW`: 2 MHz, though `FAST` blanks the 40-column screen.
  - [ ] `TRON`/`TROFF`, `RENUMBER` and `HELP`: for development.
- [ ] Move the modem setup and other setup lines into an `i/setup 128`
  (`:348`, `:550`).
- [ ] The RS-232 buffers (`:295`); check the `Dbg` lightbar before turning
  the border red (`:577`).
- [ ] Reorganize `im`'s line numbers for the 128 (`core/3_0-preface.lbl:25`,
  `:43`, `:87`).

### Docs

About 100 TODOs, mostly unfinished sections:

- [ ] `docs/prg-ampersand-calls.adoc` (22), including the empty `&,34`,
  `&,35`, `&,36`, `&,55`, `&,56` and `&,63` sections.
- [ ] `docs/setting-up.adoc` (16), `docs/im-configuration.adoc` (the IM
  sections still marked TODO), `docs/toc-mockup.adoc`.
- [ ] The 1.2 sysop manual's own list (`v1.2/docs/TODO`): tables,
  screenshots, a command summary, the CMD Mods chapter.

### Tools

- [ ] 2.0 `v2/asm/Makefile`: filename conversion (`ml_rs232.prg` →
  `ml.rs232`), disk directory timestamps.
- [ ] `scripts/c64list-linter.sh` (1.2 repo): lowercase keywords.
