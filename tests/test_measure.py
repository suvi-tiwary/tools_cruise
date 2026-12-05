"""Simple test showing measure() tracking Time & Space for a DSA problem."""

from stream_cruise import enable_streaming, measure


@measure("DSA: Two Sum")
def two_sum(nums: list[int], target: int) -> tuple[int, int]:
    seen = {}
    for i, num in enumerate(nums):
        need = target - num
        if need in seen:
            return seen[need], i
        seen[num] = i
    return (-1, -1)


def test_measure():
    enable_streaming(delay=0.03, style="cyan")

    ans = two_sum(list(range(10_000)), 19_997)
    print("Two Sum indices:", ans)

    with measure("DSA: Build & Sort 20k List") as stats:
        data = sorted(range(20_000, 0, -1))
        print("Sorted first/last:", data[0], data[-1])

    print(f"Saved stats -> {stats.elapsed_ms:.2f} ms, peak {stats.peak_bytes} bytes")


if __name__ == "__main__":
    test_measure()
