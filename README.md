# EdgeMAC-8

A signed INT8 multiply-accumulate (MAC) accelerator with ReLU activation
and saturation, designed for a 1x1 Tiny Tapeout tile on the SkyWater
SKY130 process.

This is the core operation behind quantized neural network inference:
accumulate weight x input products, then apply an activation function.

## How it works

The design is controlled by a 2-bit opcode on `uio_in[1:0]`, with data
on `ui_in[7:0]` and the result on `uo_out[7:0]`.

| Opcode | Operation   | Description                              |
|--------|-------------|------------------------------------------|
| 00     | LOAD_WEIGHT | Store `ui_in` as the signed INT8 weight  |
| 01     | MAC         | `acc = acc + weight * ui_in`             |
| 10     | ACTIVATE    | `uo_out = saturate(ReLU(acc))`           |
| 11     | CLEAR       | Reset accumulator and output to 0        |

### Example

    LOAD_WEIGHT 3     weight = 3
    MAC 4             acc = 0 + 3*4 = 12
    MAC 5             acc = 12 + 3*5 = 27
    ACTIVATE          uo_out = 27 (0x1B)

## Architecture

- Signed 8x8 multiplier
- 16-bit accumulator, wide enough for repeated MAC operations
  without overflow during accumulation
- ReLU activation: negative results become 0
- Saturation: results above 127 are clamped to 127

## Verification

Verified with cocotb against a Python golden model:

- Directed tests: basic MAC, ReLU on negative results,
  saturation above 127, and clear
- 100 randomized tests with random weights and inputs,
  each checked against the Python model
- The same testbench passes at gate level on the
  synthesized netlist

## Flow

Verilog RTL -> cocotb verification -> OpenLane synthesis,
place and route -> tapeout-ready GDS on SKY130.
All CI checks (test, docs, gds) pass.

## Future work

- Bias addition before activation
- Zero-skipping for sparse inputs to save power
- Wider datapath with multiple parallel MAC units

## Author

## Contributors

- [Tarun Prathap](https://github.com/tarunprathaprs2025-dev)
- [Nithish-kumar-28](https://github.com/Nithish-kumar-28)
