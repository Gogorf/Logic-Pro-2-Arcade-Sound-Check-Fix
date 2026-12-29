#Logic Pro 2 Sound Check Patcher
#December 29, 2026
#
#Script written by ChatGPT
#Sound selection RAM addresses found by Pomme Factory (@Gogorf on GitHub)
#
#Place the two ROM files in the same directory as the script, named
#lp2-1 and lp2-2. If the hash is correct, it will apply the patch.
#
#
#
#I am not well versed in 68000 ASM enough to read it, so feeding my theory
#of the problem and the exact RAM addresses I found using MAME's built in
#cheat engine, I was able to confirm with ChatGPT the issue and a fix
#was provided.
#
#
#In the Sound Check screen, when the joystick is pressed left or right,
#the game wants to compare itself to a minimum or maximum value, but an
#oversight puts the default values back into the CPU registers before the
#comparison is made therefore making the selection stuck on that one value.
#
#This patch fixes this, and changes the minimum and maximum values for
#both the Sound Effects and BGM to a range between $00 and $FF.
#
#Once patched, a new directory called logicpro2_soundpatched will be created.
#Place the new files in the .zip of the MAME ROM. It will work in any version
#of MAME. For modern versions you will have to launch the game from the
#terminal, like so:
#  mame logicpr2.zip
#This will override the checksum mismatch preventing the game from booting.
#
#Hopefully this will work with the new FPGA core being developed by
#@kyledlester. I am not an electronics person but it should be possible
#to write the ROMs to an actual EPROM and insert it onto a real PCB.
#
#Anyways, as a long time hater of AI, I'm really appreciative that as
#a tool it helped make something I've been wanting for years, and I'm
#sure there's some other fans of the game out there too that have been
#wishing for this as well. I guess this AI thing can be good afterall...
#
#Enjoy! And Merry Christmas!

from pathlib import Path
import hashlib

EXPECTED_HASH = (
    "df5fcc79eeb6692e0b47a83e836291b6"
    "ed3810302493631b9a8dd73ceb2c8e69"
)

# Interleaved image offset, original byte, replacement byte.
PATCHES = [
    # Sound LEFT
    (0x003F6D, 0x19, 0xFF),
    (0x003F70, 0x6F, 0x66),
    (0x003F75, 0x19, 0x00),

    # Sound RIGHT
    (0x003FCF, 0x19, 0x00),
    (0x003FD1, 0x40, 0x00),
    (0x003FD2, 0x6C, 0x66),
    (0x003FD7, 0x19, 0xFF),

    # Music LEFT
    (0x003F9B, 0x03, 0xFF),
    (0x003F9E, 0x6F, 0x66),
    (0x003FA3, 0x03, 0x00),

    # Music RIGHT
    (0x003FF9, 0x03, 0x00),
    (0x003FFB, 0x40, 0x00),
    (0x003FFC, 0x6C, 0x66),
    (0x004001, 0x03, 0xFF),
]


def main():
    even_path = Path("lp2-2")
    odd_path = Path("lp2-1")

    if not even_path.exists() or not odd_path.exists():
        raise SystemExit("Original ROM files not found.")

    even = even_path.read_bytes()
    odd = odd_path.read_bytes()

    if len(even) != 0x80000 or len(odd) != 0x80000:
        raise SystemExit("Unexpected ROM size.")

    # Reconstruct original interleaved image.
    image = bytearray()

    for e, o in zip(even, odd):
        image.extend((e, o))

    digest = hashlib.sha256(image).hexdigest()

    if digest != EXPECTED_HASH:
        raise SystemExit("Original ROM SHA-256 mismatch.")

    print("Original ROM verified.")

    # Validate ALL bytes before modifying anything.
    for address, expected, replacement in PATCHES:
        actual = image[address]

        if actual != expected:
            raise SystemExit(
                f"Mismatch at {address:06X}: "
                f"expected {expected:02X}, "
                f"found {actual:02X}"
            )

    print("All 14 original bytes verified.")

    # Apply patches to reconstructed image.
    for address, expected, replacement in PATCHES:
        image[address] = replacement
        print(
            f"{address:06X}: "
            f"{expected:02X} -> {replacement:02X}"
        )

    # Split back into original ROM byte lanes.
    patched_even = bytes(image[0::2])
    patched_odd = bytes(image[1::2])

    output = Path("logicpro2_soundpatched")
    output.mkdir(exist_ok=True)

    (output / "lp2-2").write_bytes(patched_even)
    (output / "lp2-1").write_bytes(patched_odd)

    # Reassemble and verify output.
    check = bytearray()

    for e, o in zip(patched_even, patched_odd):
        check.extend((e, o))

    print("\nPatched SHA-256:")
    print(hashlib.sha256(check).hexdigest())

    for address, expected, replacement in PATCHES:
        assert check[address] == replacement

    print("\nSUCCESS: All 14 changes verified.")
    print("Original ROMs remain untouched.")
    print("Output: logicpro2_soundpatched/")


if __name__ == "__main__":
    main()
