import random

import cocotb
from cocotb.triggers import Timer

all_16bit_ints = range(1 << 16)
rng = random.Random(42)
sample_x = rng.sample(all_16bit_ints, 20)
sample_y = rng.sample(all_16bit_ints, 20)


@cocotb.test()
@cocotb.parametrize(
    (
        "case",
        [
            (random.choice(sample_x), random.choice(sample_y), 1, 0, 1, 0, 1, 0),
            (random.choice(sample_x), random.choice(sample_y), 1, 1, 1, 1, 1, 1),
            (random.choice(sample_x), random.choice(sample_y), 1, 1, 1, 0, 1, 0),
            (random.choice(sample_x), random.choice(sample_y), 0, 0, 1, 1, 0, 0),
            (random.choice(sample_x), random.choice(sample_y), 1, 1, 0, 0, 0, 0),
            (random.choice(sample_x), random.choice(sample_y), 0, 0, 1, 1, 0, 1),
            (random.choice(sample_x), random.choice(sample_y), 1, 1, 0, 0, 0, 1),
            (random.choice(sample_x), random.choice(sample_y), 0, 0, 1, 1, 1, 1),
            (random.choice(sample_x), random.choice(sample_y), 1, 1, 0, 0, 1, 1),
            (random.choice(sample_x), random.choice(sample_y), 0, 1, 1, 1, 1, 1),
            (random.choice(sample_x), random.choice(sample_y), 1, 1, 0, 1, 1, 1),
            (random.choice(sample_x), random.choice(sample_y), 0, 0, 1, 1, 1, 0),
            (random.choice(sample_x), random.choice(sample_y), 1, 1, 0, 0, 1, 0),
            (random.choice(sample_x), random.choice(sample_y), 0, 0, 0, 0, 1, 0),
            (random.choice(sample_x), random.choice(sample_y), 0, 1, 0, 0, 1, 1),
            (random.choice(sample_x), random.choice(sample_y), 0, 0, 0, 1, 1, 1),
            (random.choice(sample_x), random.choice(sample_y), 0, 0, 0, 0, 0, 0),
            (random.choice(sample_x), random.choice(sample_y), 0, 1, 0, 1, 0, 1),
        ],
    )
)
async def test_ALU(dut, case: tuple[int, int, int, int, int, int, int, int]):
    x, y, zx, zy, nx, ny, f, no = case
    dut.x.value = x
    dut.y.value = y
    dut.zx.value = zx
    dut.zy.value = zy
    dut.nx.value = nx
    dut.ny.value = ny
    dut.f.value = f
    dut.no.value = no

    expected_out = 0
    expected_zr = 0
    expected_ng = 0
    if zx:
        x = 0
    if nx:
        x = 0xFFFF - (x & 0xFFFF)
    if zy:
        y = 0
    if ny:
        y = 0xFFFF - (y & 0xFFFF)
    if f:
        expected_out = (x + y) & 0xFFFF
    else:
        expected_out = x & y
    if no:
        expected_out = 0xFFFF - (expected_out & 0xFFFF)
    if expected_out == 0:
        expected_zr = 1
    msb = (expected_out >> 15) & 1
    if msb:  # in two's complement when the msb is 1 that means the number is negative
        expected_ng = 1

    await Timer(1, unit="ns")

    assert (
        dut.out.value == expected_out
        and dut.zr.value == expected_zr
        and dut.ng.value == expected_ng
    ), (
        f"Expected out={expected_out:b}, zr={expected_zr}, ng={expected_ng}, "
        f"got out={int(dut.out.value):b}, zr={int(dut.zr.value)}, ng={int(dut.ng.value)} "
        f"when x={case[0]:b}, y={case[1]:b}, zx={zx}, zy={zy}, nx={nx}, ny={ny}, f={f}, no={no}"
    )
