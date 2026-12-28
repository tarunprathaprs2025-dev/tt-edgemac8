## How it works

EdgeMAC-8 is an INT8 multiply-accumulate accelerator for edge AI inference.
It stores one signed 8-bit weight, multiplies it with a stream of signed
8-bit input values, and accumulates the products in a 16-bit accumulator.
A ReLU activation with saturation to 255 produces the final 8-bit result.

The operation is selected by a 2-bit opcode on uio[1:0]:

- 00: LOAD_WEIGHT - store the value on ui_in as the weight
- 01: MAC - acc = acc + weight * ui_in
- 10: ACTIVATE - apply ReLU and saturation, output on uo_out
- 11: CLEAR - reset the accumulator and result to zero

## How to test

1. Apply reset (rst_n = 0), then release it.
2. Set opcode to 11 (CLEAR) for one clock cycle.
3. Set ui_in = 3 and opcode to 00 (LOAD_WEIGHT) for one clock cycle.
4. Set ui_in = 4 and opcode to 01 (MAC) for one clock cycle.
5. Set ui_in = 5 and opcode to 01 (MAC) for one clock cycle.
6. Set opcode to 10 (ACTIVATE) for one clock cycle.
7. The output uo_out should read 27, since 3*4 + 3*5 = 27.

The design is verified with a self-checking cocotb testbench that runs
directed tests for ReLU and saturation, plus 100 randomized tests checked
against a Python reference model.

## External hardware

None. The design uses only the standard Tiny Tapeout pins.
