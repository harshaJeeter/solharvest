"""Benchmark suite for measuring node compute performance."""
import time
from typing import Dict


def run_benchmark() -> Dict[str, float]:
    """Run CPU and memory benchmarks and return a normalized score.

    Returns:
        Dictionary with cpu_score, memory_score, and overall benchmark_score.
    """
    cpu_score = _cpu_benchmark()
    memory_score = _memory_benchmark()

    # Normalize: higher is better
    # CPU: based on how fast we can find primes (baseline ~1.0 for a single modern core)
    # Memory: based on allocation/access speed
    overall = (cpu_score * 0.7 + memory_score * 0.3)

    return {
        "cpu_score": round(cpu_score, 3),
        "memory_score": round(memory_score, 3),
        "benchmark_score": round(overall, 3),
    }


def _cpu_benchmark() -> float:
    """CPU benchmark: time to find primes up to 100000 using sieve of Eratosthenes.

    Returns a score where higher is better (inversely proportional to time).
    """
    start = time.perf_counter()

    limit = 100000
    sieve = [True] * (limit + 1)
    sieve[0] = sieve[1] = False

    for i in range(2, int(limit**0.5) + 1):
        if sieve[i]:
            for j in range(i * i, limit + 1, i):
                sieve[j] = False

    # Count primes (forces computation to not be optimized away)
    _ = sum(sieve)

    elapsed = time.perf_counter() - start

    # Normalize: ~0.05s on a modern core -> score of 1.0
    baseline = 0.05
    return baseline / max(elapsed, 0.001)


def _memory_benchmark() -> float:
    """Memory benchmark: time to allocate and access a large array.

    Returns a score where higher is better.
    """
    start = time.perf_counter()

    # Allocate 10MB worth of integers and access them
    size = 1_000_000
    data = list(range(size))

    # Sequential access pattern
    total = 0
    for i in range(0, size, 100):
        total += data[i]

    # Random-ish access pattern
    for i in range(0, size, 997):
        total += data[i]

    elapsed = time.perf_counter() - start

    # Normalize: ~0.1s on modern hardware -> score of 1.0
    baseline = 0.1
    return baseline / max(elapsed, 0.001)
