"""Whole-game tables: each half solved backward in clock time over all of its 1,800 seconds.

The second half (Q3 and Q4) ends in a win, tie or loss. The first half (Q1 and Q2)
ends at the second-half kickoff, valued by the solved second half with both teams
at three timeouts, so no win-probability leaf is used anywhere.

The clock counts seconds left in the half. The earlier quarter ends at 900 s, where
the clock stops and play resumes in the next quarter with the same possession and
timeouts. Out of bounds stops the clock only in the last 2:00 of the first half and
the last 5:00 of the second half (see ``PlanningLaws.build(whole_half=True)``).

A half has one table per margin (and, in the first half, per second-half receiver).
Every margin's snap values at a clock second depend only on earlier seconds, so the
margins are spread over worker processes that write into shared memory-mapped tables
and wait for each other once per clock second.
"""

from __future__ import annotations

import multiprocessing as mp
import multiprocessing.connection
import os
import traceback
import uuid
from collections.abc import Callable
from functools import cache
from pathlib import Path

import numpy as np

from .laws import PlanningLaws
from .possession import NT, HalfGame


def halftime_value(second_half: HalfGame) -> Callable[[int, bool], float]:
    """O's value at the second-half kickoff, by O's margin and whether O receives it.

    Margins beyond the second half's cap are valued at the cap.
    """
    cont = second_half.continuation(False)
    T, cap = second_half.horizon, second_half.cap

    @cache
    def value(margin: int, receives: bool) -> float:
        m = int(np.clip(margin, -cap, cap))
        table = cont.receive(m) if receives else cont.kick(m)
        return float(table[T, 3, 3])

    return value


def _work(half: HalfGame, keys: list, barrier, out: dict, paths: dict, token: str) -> None:
    try:
        half.solve(keys, barrier, out)
        for key in keys:
            _save(paths[key], out[key], token)
    except BaseException:  # noqa: BLE001 - any failure must release the other workers
        traceback.print_exc()
        barrier.abort()  # the other workers stop waiting for this one
        os._exit(1)
    os._exit(0)


def _tmp(path: Path, token: str, pid: int) -> Path:
    """This solve's (``token``) worker ``pid``'s temporary file: unique across processes and nodes."""
    return path.with_name(f"{path.stem}.{token}-{pid}.tmp.npy")


def _save(path: Path, snap: np.ndarray, token: str) -> None:
    tmp = _tmp(path, token, os.getpid())
    np.save(tmp, np.asarray(snap).astype(np.float16))
    tmp.replace(path)


def solve_half(laws: PlanningLaws, leaf, cap: int, paths: dict[tuple[int, bool], Path], *, max_to_go: int = 20,
               defense_calls=None, halftime: Callable[[int, bool], float] | None = None, workers: int = 1,
               scratch: Path | None = None) -> None:
    """Solve one whole half and save each margin's snap values (half precision) to ``paths``."""
    kwargs = {} if defense_calls is None else {"defense_calls": defense_calls}
    half = HalfGame(laws, leaf, cap, max_to_go, halftime=halftime, **kwargs)
    keys = list(half.games)
    if set(keys) != set(paths):
        raise ValueError("paths must cover every margin key of the half")
    workers = max(1, min(workers, len(keys)))
    if workers == 1:
        tables = half.solve()
        for key in keys:
            _save(paths[key], tables[key].snap, uuid.uuid4().hex)
        return
    if halftime is not None:  # fill the cache once, before forking
        for m in range(-cap - 16, cap + 17):
            for r in (False, True):
                halftime(m, r)
    scratch = Path(scratch or os.environ.get("TMPDIR", "/tmp")) / f"whole-q{laws.quarter}-{os.getpid()}"
    scratch.mkdir(parents=True, exist_ok=True)
    try:
        out = {}
        for m, r in keys:
            game = half.games[(m, r)]
            shape = (laws.horizon + 1, game.np, NT, NT)
            out[(m, r)] = np.lib.format.open_memmap(scratch / f"m{m}_r{int(r)}.npy", mode="w+",
                                                    dtype=np.float32, shape=shape)
        ctx = mp.get_context("fork")
        barrier = ctx.Barrier(workers)
        token = uuid.uuid4().hex
        procs = [ctx.Process(target=_work, args=(half, keys[i::workers], barrier, out, paths, token))
                 for i in range(workers)]
        try:
            for p in procs:
                p.start()
            running = {p.sentinel: p for p in procs}
            while running:  # a worker killed outright never releases the barrier: stop the rest
                for sentinel in mp.connection.wait(list(running)):
                    p = running.pop(sentinel)
                    p.join()
                    if p.exitcode != 0:
                        raise RuntimeError(f"a whole-half worker failed (exit code {p.exitcode})")
        finally:
            for p in procs:
                if p.is_alive():
                    p.terminate()
                if p.pid is not None:
                    p.join()
            for p in procs:  # half-written outputs of workers stopped mid-save
                if p.pid is not None:
                    for path in paths.values():
                        _tmp(path, token, p.pid).unlink(missing_ok=True)
    finally:
        for f in scratch.glob("*.npy"):
            f.unlink()
        scratch.rmdir()
