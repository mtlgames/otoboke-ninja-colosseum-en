# Compression, pointers, free space

## LZSS blocks (verified: all 152 blocks decode to their stated size and round-trip, `tools/lzss.py --selftest`)

- Routine `$81:860A`: A = bank, X = address of the size field, output to `$7F:0000`. A copy at `$81:84F6` has 10 callers
  (not read, **guess**: a variant with another destination).
- Block: u16 n, u32 unpacked size, stream; n counts the u32 and the stream. Pointers aim at the u32, so n sits at -2.
- Stream: Okumura LZSS. 4096-byte ring cleared to 0, start `$FEE`, flags LSB first, 1 = literal, match = 12-bit ring
  position + 4-bit length (3-18).
- A block never crosses a 32 KB bank (`LDA ($0F),y` with a fixed DBR).
- `$94:83C6` is cut off in the original (1524 of 2048 bytes): the codec allows that one.
- `$9C:E428`-`$9C:F733` (5 blocks) have no reference anywhere: unused leftovers, no text.
- The original packer is Okumura's stock `LZSS.C` encoder with a zero-filled ring. `compress()` is a port of it and gives
  the original bytes for all 152 blocks (**verified**, `tests/test_repack.py`).

Blocks and their pointers: `tools/blocks.tsv` (`tools/lzss.py map` writes it from the ROM, `--selftest` compares). Unpacked
blocks: `python -X utf8 tools/lzss.py extract` -> `work/blocks/`. Putting edits back: `tools/repack.py`.

## Pointers

- Most callers use immediates: `LDX #addr : LDA #bank : JSL $81860A`. Moving a block = patching those operands, listed in
  `tools/blocks.tsv` (other 3-byte hits, all inside `$80`-`$9F` data, are chance matches). `repack.py` does it.
- 3-byte tables (addr16, bank): `$89:8000` 17 scenario tilesets and `$94:8000` 16 maps, `$94:B658` 41 VS maps,
  `$84:A891` 8 VS tilesets.
- Sprite lists: u16 tables in the list's own bank (`engine.md`).

## Free space

- 1 MiB LoROM, FastROM, no SRAM. **Use expansion**: grow to 2 MiB (header `$7FD7` = `$0B`) and put moved blocks in banks
  `$A0-$BF`. The original never touches them, so nothing needs proving free.
- Inside the ROM there are only candidates: bank tails filled with `$AA/$EA`-like noise (about 5 KB each at the end of
  `$84-$87`, less in `$88-$8F`). **Guess**, no runs of 00/FF exist; not needed.
