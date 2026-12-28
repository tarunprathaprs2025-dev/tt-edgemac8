import cocotb
import random
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles, RisingEdge, FallingEdge, Timer

LOAD_WEIGHT = 0b00
MAC         = 0b01
ACTIVATE    = 0b10
CLEAR       = 0b11

async def cycle(dut, opcode, data=0):
    await FallingEdge(dut.clk)
    dut.uio_in.value = opcode
    dut.ui_in.value = data & 0xFF
    await RisingEdge(dut.clk)
    await Timer(1, unit="us")

def expected_result(acc):
    if acc < 0:
        return 0
    if acc > 255:
        return 255
    return acc

@cocotb.test()
async def test_edgemac8(dut):
    dut._log.info("Start EdgeMAC-8 test")

    clock = Clock(dut.clk, 10, unit="us")
    cocotb.start_soon(clock.start())

    # Reset
    dut.ena.value = 1
    dut.ui_in.value = 0
    dut.uio_in.value = 0
    dut.rst_n.value = 0
    await ClockCycles(dut.clk, 10)
    dut.rst_n.value = 1

    # Test 1: 3*4 + 3*5 = 27
    await cycle(dut, CLEAR)
    await cycle(dut, LOAD_WEIGHT, 3)
    await cycle(dut, MAC, 4)
    await cycle(dut, MAC, 5)
    await cycle(dut, ACTIVATE)
    assert int(dut.uo_out.value) == 27, f"Test 1 failed: got {int(dut.uo_out.value)}"
    dut._log.info("Test 1 passed: 3*4 + 3*5 = 27")

    # Test 2: negative result, ReLU must give 0
    await cycle(dut, CLEAR)
    await cycle(dut, LOAD_WEIGHT, -5)
    await cycle(dut, MAC, 4)
    await cycle(dut, ACTIVATE)
    assert int(dut.uo_out.value) == 0, f"Test 2 failed: got {int(dut.uo_out.value)}"
    dut._log.info("Test 2 passed: ReLU(-20) = 0")

    # Test 3: saturation, result must stop at 255
    await cycle(dut, CLEAR)
    await cycle(dut, LOAD_WEIGHT, 100)
    await cycle(dut, MAC, 100)
    await cycle(dut, ACTIVATE)
    assert int(dut.uo_out.value) == 255, f"Test 3 failed: got {int(dut.uo_out.value)}"
    dut._log.info("Test 3 passed: saturation at 255")

    # Test 4: 100 random tests, checked against a Python model
    random.seed(42)
    for i in range(100):
        weight = random.randint(-128, 127)
        data_values = [random.randint(-128, 127) for _ in range(4)]
        acc = sum(weight * d for d in data_values)

        await cycle(dut, CLEAR)
        await cycle(dut, LOAD_WEIGHT, weight)
        for d in data_values:
            await cycle(dut, MAC, d)
        await cycle(dut, ACTIVATE)

        got = int(dut.uo_out.value)
        exp = expected_result(acc)
        assert got == exp, f"Random test {i} failed: weight={weight} data={data_values} expected={exp} got={got}"

    dut._log.info("All 100 random tests passed")
    dut._log.info("EdgeMAC-8 verification complete")
