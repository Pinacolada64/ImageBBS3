#!/usr/bin/env python3
"""
Image BBS Serial Number Assembler
GUI tool to set the serial number in boot.s, assemble with Kick Assembler,
and write the result as "boot 3.0" onto a .d64 disk image.
"""

import customtkinter as ctk
from tkinter import messagebox
import subprocess
import os
import re
import tempfile
from pathlib import Path

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
SCRIPT_DIR = Path(__file__).parent.resolve()
BOOT_S = SCRIPT_DIR / "boot.s"
EQUAT_S = SCRIPT_DIR / "equat.s"
KICKASS_JAR = SCRIPT_DIR / "KickAss.jar"
DEFAULT_SERIAL = "I0001"
D64_PATH = SCRIPT_DIR / "boot.d64"
PRG_NAME_ON_DISK = "BOOT 3.0"          # how it appears in the C64 directory
DISK_NAME = "IMAGE BOOT"
DISK_ID = "30"
PETSCII_CODEC = "petscii_c64en_uc"

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


def _patch_d64_library():
    """Fix d64 library str/bytes handling for modern Python."""
    from d64.d64_image import D64Image

    def fixed_name_setter(self, nam):
        if isinstance(nam, str):
            nam = nam.encode(PETSCII_CODEC, errors="replace")
        self.bam_block.set(0x90, nam[:16].ljust(16, b"\xa0"))

    D64Image.name = property(D64Image.name.fget, fixed_name_setter)

    def fixed_id_setter(self, id_):
        if isinstance(id_, str):
            id_ = id_.encode(PETSCII_CODEC, errors="replace")
        self.bam_block.set(0xa2, id_[:2].ljust(2, b"\xa0"))

    D64Image.id = property(D64Image.id.fget, fixed_id_setter)


class SerialAssemblerApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Image BBS – Serial Number Assembler")
        self.geometry("560x480")
        self.minsize(500, 420)
        self.resizable(True, True)

        # Center window
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (560 // 2)
        y = (self.winfo_screenheight() // 2) - (480 // 2)
        self.geometry(f"+{x}+{y}")

        self._build_ui()
        self._load_current_serial()

    def _build_ui(self):
        # Header
        header = ctk.CTkLabel(
            self,
            text="Image BBS Serial Number Assembler",
            font=ctk.CTkFont(size=20, weight="bold"),
        )
        header.pack(pady=(18, 4))

        sub = ctk.CTkLabel(
            self,
            text="Set serial → assemble boot.s → write “boot 3.0” to a .d64 image",
            font=ctk.CTkFont(size=13),
            text_color="gray70",
        )
        sub.pack(pady=(0, 12))

        # Serial input frame
        input_frame = ctk.CTkFrame(self)
        input_frame.pack(padx=30, pady=6, fill="x")

        ctk.CTkLabel(
            input_frame,
            text="Serial Number:",
            font=ctk.CTkFont(size=14),
        ).pack(side="left", padx=(15, 10), pady=14)

        self.serial_entry = ctk.CTkEntry(
            input_frame,
            width=200,
            font=ctk.CTkFont(size=16, family="Courier"),
            placeholder_text="e.g. I0001",
        )
        self.serial_entry.pack(side="left", padx=(0, 15), pady=14)
        self.serial_entry.bind("<Return>", lambda e: self.assemble())

        # Buttons
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(pady=10)

        self.assemble_btn = ctk.CTkButton(
            btn_frame,
            text="Assemble & Write to D64",
            width=200,
            height=38,
            font=ctk.CTkFont(size=14, weight="bold"),
            command=self.assemble,
        )
        self.assemble_btn.pack(side="left", padx=8)

        self.open_btn = ctk.CTkButton(
            btn_frame,
            text="Open Output Folder",
            width=150,
            height=38,
            font=ctk.CTkFont(size=13),
            fg_color="gray40",
            hover_color="gray30",
            command=self.open_folder,
        )
        self.open_btn.pack(side="left", padx=8)

        # Status / log
        ctk.CTkLabel(
            self,
            text="Status / Log:",
            font=ctk.CTkFont(size=13),
        ).pack(anchor="w", padx=30, pady=(12, 4))

        self.log = ctk.CTkTextbox(
            self,
            height=200,
            font=ctk.CTkFont(size=12, family="Courier"),
            wrap="word",
        )
        self.log.pack(padx=30, pady=(0, 15), fill="both", expand=True)

        self._log("Ready. Enter a serial number and click Assemble & Write to D64.")
        self._check_files()

    def _log(self, msg: str, clear: bool = False):
        if clear:
            self.log.delete("1.0", "end")
        self.log.insert("end", msg + "\n")
        self.log.see("end")

    def _check_files(self):
        missing = []
        if not BOOT_S.exists():
            missing.append("boot.s")
        if not EQUAT_S.exists():
            missing.append("equat.s")
        if not KICKASS_JAR.exists():
            missing.append("KickAss.jar")
        if missing:
            self._log(f"⚠ Missing: {', '.join(missing)}")
            self._log("Place boot.s, equat.s and KickAss.jar next to this script.")
        else:
            self._log("✓ Found boot.s, equat.s and KickAss.jar")

    def _load_current_serial(self):
        if not BOOT_S.exists():
            self.serial_entry.insert(0, DEFAULT_SERIAL)
            return
        try:
            text = BOOT_S.read_text(encoding="utf-8", errors="replace")
            m = re.search(
                r'serial:\s*\n\s*\.encoding\s+"petscii_mixed"\s*\n\s*\.text\s+"([^"]+)"',
                text,
                re.IGNORECASE | re.MULTILINE,
            )
            if m:
                self.serial_entry.insert(0, m.group(1))
            else:
                self.serial_entry.insert(0, DEFAULT_SERIAL)
        except Exception:
            self.serial_entry.insert(0, DEFAULT_SERIAL)

    def _update_boot_s(self, serial: str) -> bool:
        try:
            text = BOOT_S.read_text(encoding="utf-8", errors="replace")
            pattern = re.compile(
                r'(serial:\s*\n\s*\.encoding\s+"petscii_mixed"\s*\n\s*\.text\s+")([^"]+)(")',
                re.IGNORECASE | re.MULTILINE,
            )
            new_text, count = pattern.subn(rf"\1{serial}\3", text, count=1)
            if count == 0:
                self._log("ERROR: Could not find the serial string in boot.s")
                return False
            BOOT_S.write_text(new_text, encoding="utf-8")
            self._log(f"✓ Updated boot.s → serial “{serial}”")
            return True
        except Exception as e:
            self._log(f"ERROR updating boot.s: {e}")
            return False

    def _run_kickass(self, out_prg: Path) -> bool:
        if not KICKASS_JAR.exists():
            self._log("ERROR: KickAss.jar not found!")
            return False

        cmd = [
            "java", "-jar", str(KICKASS_JAR),
            str(BOOT_S),
            "-o", str(out_prg),
        ]
        self._log("Running Kick Assembler…")

        try:
            result = subprocess.run(
                cmd,
                cwd=str(SCRIPT_DIR),
                capture_output=True,
                text=True,
                timeout=30,
            )
            if result.stdout.strip():
                for line in result.stdout.strip().splitlines()[-6:]:
                    self._log("  " + line)
            if result.stderr.strip():
                self._log(result.stderr.strip())

            if result.returncode != 0:
                self._log(f"✗ Assembler failed (exit {result.returncode})")
                return False

            if not out_prg.exists():
                self._log("ERROR: Assembler succeeded but PRG was not created.")
                return False

            size = out_prg.stat().st_size
            self._log(f"✓ Assembled → {out_prg.name} ({size} bytes)")
            return True

        except subprocess.TimeoutExpired:
            self._log("ERROR: Assembler timed out.")
            return False
        except FileNotFoundError:
            self._log("ERROR: Java not found on PATH.")
            return False
        except Exception as e:
            self._log(f"ERROR: {e}")
            return False

    def _write_to_d64(self, prg_path: Path) -> bool:
        """Create a fresh .d64 and write the PRG as 'BOOT 3.0'."""
        try:
            from d64 import DiskImage
            _patch_d64_library()

            if D64_PATH.exists():
                D64_PATH.unlink()

            DiskImage.create("d64", D64_PATH, DISK_NAME, DISK_ID)
            self._log(f"✓ Created disk image: {D64_PATH.name}")

            prg_data = prg_path.read_bytes()

            with DiskImage(D64_PATH, mode="w") as disk:
                fname = PRG_NAME_ON_DISK.encode(PETSCII_CODEC, errors="replace")
                path = disk.path(fname)
                with path.open("wb", ftype="PRG") as f:
                    f.write(prg_data)

            with DiskImage(D64_PATH, mode="r") as disk:
                entries = list(disk.iterdir())
                if not entries:
                    self._log("ERROR: File was not written to the D64.")
                    return False
                entry = entries[0]
                self._log(
                    f"✓ Written as “{PRG_NAME_ON_DISK}”  "
                    f"({entry.entry.size} block(s), {entry.size_bytes} bytes)"
                )
                self._log(f"  Disk name: {DISK_NAME}  ID: {DISK_ID}")
                self._log(f"  Image: {D64_PATH}")

            return True

        except Exception as e:
            self._log(f"ERROR writing D64: {e}")
            import traceback
            self._log(traceback.format_exc())
            return False

    def assemble(self):
        serial = self.serial_entry.get().strip()
        if not serial:
            messagebox.showwarning("Missing Serial", "Please enter a serial number.")
            return
        if len(serial) > 8:
            messagebox.showwarning(
                "Serial Too Long",
                "Keep the serial to 8 characters or fewer.",
            )
            return

        self.assemble_btn.configure(state="disabled", text="Working…")
        self._log(f"\n═══ Serial “{serial}” ═══", clear=False)
        self.update()

        if not self._update_boot_s(serial):
            self.assemble_btn.configure(state="normal", text="Assemble & Write to D64")
            return

        with tempfile.TemporaryDirectory() as tmp:
            tmp_prg = Path(tmp) / "boot.prg"
            if not self._run_kickass(tmp_prg):
                self.assemble_btn.configure(state="normal", text="Assemble & Write to D64")
                return

            ok = self._write_to_d64(tmp_prg)

        self.assemble_btn.configure(state="normal", text="Assemble & Write to D64")

        if ok:
            messagebox.showinfo(
                "Success",
                f"boot.d64 created successfully!\n\n"
                f"Serial : {serial}\n"
                f"File on disk : {PRG_NAME_ON_DISK}\n"
                f"Image : {D64_PATH}\n\n"
                f"On a C64 / emulator:\n"
                f'  LOAD"BOOT 3.0",8,1',
            )
        else:
            messagebox.showerror("Failed", "Something went wrong – see the log.")

    def open_folder(self):
        folder = str(SCRIPT_DIR)
        try:
            if os.name == "nt":
                os.startfile(folder)
            elif hasattr(os, "uname") and os.uname().sysname == "Darwin":
                subprocess.run(["open", folder], check=False)
            else:
                subprocess.run(["xdg-open", folder], check=False)
        except Exception:
            messagebox.showinfo("Folder", f"Output folder:\n{folder}")


if __name__ == "__main__":
    app = SerialAssemblerApp()
    app.mainloop()
