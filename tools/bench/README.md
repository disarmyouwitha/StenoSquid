# Dictionary Phase 0

These tools measure the current design before any storage rewrite. The first
hardware pass is read-only: it does not install, repair, import, reset, reorder
or toggle dictionaries. Existing personal entries, selections and Practice
progress stay intact. Use matching source and firmware.

## 1. Footprint and reproducible inputs

```sh
python3 tools/bench/dictionary_footprint.py
```

Writes `build/dictionary-phase0/footprint/footprint.json` and `footprint.csv`.
It hash-checks pinned sources, uses the real compact compiler and verifies every
source lookup in the generated individual and combined images. It also measures
current single-dictionary log import allocations. Candidate A/B allocation,
reserve, staging and 50k/100k/190k/200k growth figures are explicitly **estimates**;
allocator churn and fault recovery are not simulated by this tool.

Measurement `.bin` files are compiled at one comparison address to measure
space. They are not firmware installation files. Use `StenoSquidManager.html`
for ordinary setup and provisioning.

### Tightened Candidate A gate

```sh
python3 tools/bench/candidate_a_footprint.py
```

Reads the hash-verified source files and compact report from the first command.
Builds and validates three host-only shared-log byte images and writes
`build/dictionary-phase0/candidate-a/report.json`. Index probes, exact record and
index allocations, lower bounds and staging assumptions are reported separately.
The `.bin` files are never uploadable keyboard images. This experiment does not
implement catalog recovery or GC; it evaluates space before investing in them.
See [the resulting decision](../../docs/archive/dictionary-storage-decision.md).

## 2. Read-only hardware baseline

Flash this branch's **Left-Diagnostic** image and a matching **Right-Default**
image. Close browser editor connections and leave the left connected by USB.
Install the Python dependencies using `python3 -m pip install -r requirements.txt`.

```sh
python3 tools/bench/run_dictionary_benchmark.py
```

If multiple keyboards are connected, add `--serial USB_SERIAL_NUMBER`.
Do not type during this first lookup-only test. Every named compiled dictionary
gets deterministic one/two/3+ stroke cases where available and a verified missing
outline. These same sampled outlines also go through the existing personal log
and enabled stack; personal-log misses are labeled observations, not equivalent
hit benchmarks. Existing personal entries are exported and checked as hits too.
No synthetic entries are written. `--reverse` adds one reverse query per named
dictionary; it can take much longer than forward lookup.

The result folder contains raw cycle samples, JSON metadata, a CSV summary and a
local personal backup. Reports remain under ignored `build/`; personal data is
not automatically published. The diagnostics use the Cortex-M4 DWT counter at
`SystemCoreClock`, not the lower-resolution system tick. Per-query timestamps
use wrap-safe unsigned differences. Each forward case has 32 timings; reverse
cases have one. Reporting and counter collection happen outside the timed loop.

`xip_word_loads` counts software word loads through the protected XIP helpers in
`0x12000000..0x12FFFFFF`, **not** measured SPI transactions or cache misses.
`personal_read_calls/bytes` count reads through the shared Native journal adapter; they
are a separate layer and must not be added to XIP counts. Counts are from one
additional untimed query. The compiled counter branches still have a small
instruction overhead when disabled. No cold-cache or isolated thread-CPU claim
is made; elapsed cycles include interrupt preemption.

## 3. Real typing trace

Enter ordinary Javelin, release all keys and focus an empty editor. Then run:

```sh
python3 tools/bench/run_dictionary_benchmark.py --capture-seconds 20
```

Type a known passage, including several multi-stroke words, during the announced
window. Do not change modes or use the browser editor during it. The logger
keeps up to 128 complete chords in RAM and reports overflow separately. It
records final-release handler duration, outline mask, uptime and outcome:
`0` interrupted/dropped, `1` processed, `2` ignored (such as Practice input).
The duration covers lock acquisition, engine processing, hints and display
publication, plus measurement overhead; it excludes queue wait and eventual
USB/BLE delivery. Starting/stopping midway through a chord can omit that chord.
Compare the editor's text yourself: processed input is not proof of the intended
translation, and a successful trace is not yet an automated 200/400 WPM replay.
The diagnostic's old per-stroke serial timing print is disabled in this mode.

## Still required before selecting storage

- An equivalent populated-log corpus and explicit multi-dictionary A/B/C prototypes.
- 10,000-edit/replacement/delete churn and staging/fragmentation measurements.
- Controlled 200 WPM / 300–400 WPM burst replay with exact output checks.
- Contention with GC/rebuilds, idle/deep-sleep wake and near-full tests.
- Runtime peaks beyond the reported HID stack watermark; isolated CPU/current
  measurements where hardware supports them.

Do not turn this initial baseline into a capacity or zero-stroke-loss promise.


## Candidate B reference prototype

The next host-only correctness stage lives under `tools/storage/`. See
[its design, commands and limits](../../docs/archive/hybrid-storage-prototype.md).
It is independent of the diagnostic firmware and never accesses real USB/flash.

## 64 MiB dictionary qualification

The Phase 1 fixture uses pinned factory packages plus seeded synthetic compact
dictionaries and edits. It records corpus hashes, catalog order, allocated
extents and the expected result and owner for each lookup. It contains 49
one-stroke full-stack misses. Their shapes are separate from the synthetic
compact keys, and fixture generation excludes every pinned and seeded key.
Each generated compact includes a one-stroke table.

Prepare pinned sources with `tools/dictionaries/prepare.py`, then build the
offline fixture.

```sh
python3 tools/bench/phase1_fixture.py --out build/phase1-fixture
```

The default corpus enforces space for the firmware's maintenance reserve and
replacement indexes. It retains one small named compact so consolidation can
be preflighted at high addresses. The report gives actual installed and active
counts and the largest free run. `--skip-fill` and the entry-count arguments
allow smoke fixtures. The emitted recovery JSON replaces the target pool when
restored. Use it only on an authorized target with a verified prior backup.

Build the host replay binary using the pinned Javelin source.

```sh
PYTHONPATH=tools/bench python3 - /path/to/javelin-steno <<'PY'
from pathlib import Path
from run_typing_replay import build_engine, compiler
import sys

build_engine(Path(sys.argv[1]), Path("build/phase1-host"), Path("tools/bench/typing_replay.cc"),
             compiler(), optimization="-O2")
PY
python3 tools/bench/phase1_host.py build/phase1-host/typing_replay \
  --fixture build/phase1-fixture --out build/phase1-paced --paced
python3 tools/bench/phase1_host.py build/phase1-host/typing_replay \
  --fixture build/phase1-fixture --out build/phase1-matrix --dormant-trials 3 --active-sweep
```

Host reports check each stroke and lookup owner and record processing latency,
journal reads and bytes, and compact provider calls. Host timing captures the
simulated NOR and the pinned engine. It does not cover QSPI, device scheduling,
BLE, or physical scan timing.

Add `config/boardsource-wireless-corne/phase1-everyday.conf` to the everyday
left build's extra configuration files to open the 32-slot qualification pool
with normal firmware. Use `config/boardsource-wireless-corne/phase1-replay.conf`
for the instrumented device checks and keyboard replay below. For replay on the
64 MiB Boardsource, use the standard left-half configuration with this fragment
and the optional `lab-bootloader.conf`. The build combining replay with the
experimental startup profiling fragments faulted before opening the pool.

```sh
python3 tools/bench/phase1_device.py --serial SERIAL \
  --fixture build/phase1-fixture/fixture.json --report build/phase1-device.json
python3 tools/bench/run_device_replay.py --serial SERIAL \
  --fixture build/phase1-fixture/fixture.json --wpm 300 --repeat 5 \
  --report build/phase1-device-300.json
```

Use the same replay runner for 350 or 400 WPM bursts with one repeat. Focus the
capture window and click **Start replay**. The waiting window releases the USB
console so the Manager can save dictionary changes. Start checks the live
fixture again before sending any strokes. Leave the keys alone during injection.
The replay validates
the injected chord sequence on the board and the final text on the host.
`--prefix-strokes 54` keeps the sustained run's stroke spacing and records
individual host key events around the `probe012` miss and undo. Use
`--start-when-focused` only when the capture window should start immediately.
`phase1_device.py` reports the first sample from each distinct miss and the
subsequent same-outline samples separately.

After collecting live-tail replay results, use `phase1_device.py --checkpoint`
with a new report path to publish a replacement checkpoint. This changes
the fixture's catalog and journal state. The check records the physical
replacement index blocks, rechecks integrity, and repeats the lookup oracle.

### Full-pool boot timing

Start the timer with the everyday firmware and the 32-dictionary pool in place,
then reboot or power-cycle the left half. The report measures from USB console
enumeration to Javelin reporting ready and verifies the `KAT` lookup. Record cold
boot separately from idle wake within the same boot.

```sh
python3 tools/bench/phase1_boot.py --serial SERIAL \
  --report build/phase1-boot.json
```

For stage profiling, append `config/boardsource-wireless-corne/phase1-boot-profile.conf`
to the everyday 32-slot left build and pass `--profile`. The existing right
firmware can show the layer and dictionary state from the left. Keep it paired
if observing the display. Use a new report path for each of five physical cold
starts per configuration. The trace records each stage's start in device uptime
and cumulative mapped and DMA logical read calls during catalog validation.
Subtract adjacent rows for per-stage elapsed time and read counts. The USB timer
also verifies a Javelin lookup. Keep both measurements so USB enumeration and
dictionary availability can be compared separately. A failed bring-up records
`flash_unavailable` and a subsequent attempt starts again at `qspi_start`.
Pass `--stop-on-unavailable` with `--profile` to save a failed boot without
waking the flash again. On a rejected index extent, the profiler records the
expected and original CRCs. If the original check used mapped QSPI, it then
records uncached DMA and mapped-repeat CRCs in that order on the same flash
power cycle. These reads leave catalog validation's decision in place.

In the host replay of the full pool, reusing extent validation for byte-identical
catalog payloads reduced logical flash reads from 2,162,470 to 1,201,627.
Boot timing after a catalog update leaves two distinct payloads remains to be
measured on hardware.

The simulated full-pool open with matching catalogs issued 320,128 reads in
the forward index pass and 480,094 in the reverse pass. The journal pass
issued 160,300. Another 240,665 reads followed root validation, including
catalog selection and live journal recovery. Use the hardware stage trace to
check which passes dominate elapsed time. Look for redundant checks and reads
first, then measure batching, read-ahead and QSPI changes against the five-second
target. Consider extending persistent trust only if those changes fall short.
Optimistic startup requires explicit approval.

The profiled 64 MiB left build at 32 MHz reached ready 38.1 seconds after USB
appeared following a UF2 update. The journal scan took 9.1 seconds, the index
passes took 7.6 and 9.8 seconds, and catalog selection and live journal recovery
took 11.1 seconds. All 1,204,247 counted reads used mapped QSPI. See the
[post-UF2 trace](../../docs/benchmarks/phase1-startup-profile-after-uf2.json).

The physical off/on attempt hit a USB disconnect and recorded events from two
boots, so it is excluded from timing comparisons. A fresh read of the surviving
boot trace showed both roots rejected before journal scanning and the flash
reported unavailable at 1.346 seconds of uptime. See the
[attempt](../../docs/benchmarks/phase1-startup-profile-physical-attempt.json) and
[cold-boot trace](../../docs/benchmarks/phase1-startup-profile-cold-unavailable.json).
An explicit USB status check later woke the idle flash. The second full open
took 68.3 seconds from QSPI start to ready and recovered generation 2 with all
32 dictionaries. See the [recovery trace](../../docs/benchmarks/phase1-startup-profile-recovery.json).

Reusing the decoded journal key during live recovery and reading 16 index
addresses at a time reduced logical reads in the full-pool host simulation
from 1,201,627 to 971,516. In one post-UF2 run on the device, counted mapped
reads fell from 1,204,247 to 974,136, while the wait after USB appeared fell
from 38.1 to 36.9 seconds. The forward and reverse passes were 1.6 seconds
faster together. Catalog selection and live journal recovery still took
11.2 seconds despite fewer calls. This is above the five-second target.
See the [candidate post-UF2 trace](../../docs/benchmarks/phase1-startup-profile-candidate-after-uf2.json).

On a physical off/on test of the candidate, root 0 rejected the reverse index
at `0x03e90000`, and root 1 rejected the forward index at `0x03e40000`.
Both rejections occurred during extent CRC validation with mapped QSPI reads.
Flash reported unavailable at 1.631 seconds of uptime. The passive observer
did not report ready within 150 seconds. See the
[candidate cold trace](../../docs/benchmarks/phase1-startup-profile-candidate-cold.json).
An explicit USB status request triggered another full open. Javelin was ready
68.0 seconds later. Readback verified all 640,192 bytes of the two rejected
indexes against the original fixture, with both CRCs matching. The catalog
was also byte-identical, all 233 fixture lookups passed, and both roots were
valid. The board was left with the candidate and all 32 dictionaries loaded.
See the [recovery trace](../../docs/benchmarks/phase1-startup-profile-candidate-recovery.json)
and the [readback report](../../docs/benchmarks/phase1-startup-profile-candidate-readback.json).

The same-boot diagnostic at 32 MHz reproduced the failure. One root rejected
a journal at `0x039f0000`. The other rejected the forward index at
`0x03e40000`, which had expected CRC `0xd9cacb6f`. In order, the original
mapped read returned `0x64c9da5f`, uncached DMA returned `0xb5ffc392`, and
the uncached mapped repeat returned `0xbf07df31`. The three completed reads
disagreed with each other and with the expected CRC before the firmware
reported flash unavailable. This rules out a failure limited to mapped reads
in this run. See the [cold diagnostic trace](../../docs/benchmarks/phase1-startup-profile-dma-pair-cold.json).
After the flash idled, a USB status request triggered another full open.
Javelin was ready in 68.6 seconds. Both roots validated, all 32 dictionaries
were loaded with 17 free blocks, and all 233 fixture lookups passed. See the
[recovery trace](../../docs/benchmarks/phase1-startup-profile-dma-pair-recovery.json).

The 16 MHz control adds only `CONFIG_ZMK_JAVELIN_STENO_QSPI_SCK_DIVIDER=2`
to the otherwise identical 32-slot diagnostic build. Following UF2, it
reached ready in 37.0 seconds versus 36.6 seconds at 32 MHz. All 233 fixture
lookups passed, both roots validated, and 17 blocks were free. The recorder
observed no physical off/on during this run, so it gives no evidence about
whether the lower clock avoids the cold-start failure. See the
[post-UF2 trace](../../docs/benchmarks/phase1-startup-profile-16mhz-after-uf2.json)
and [lookup report](../../docs/benchmarks/phase1-startup-profile-16mhz-lookups.json).

On the next user-reported reboot, the 16 MHz control passed the first full
open. Flash reported ready at 91.295 seconds of device uptime, or 90.537
seconds after QSPI startup. The trace recorded 974,136 mapped reads and no
rejected extents or second open. After one layout command timeout, the retry
confirmed both roots valid, all 32 dictionaries, 17 free blocks, and all 233
fixture lookups passing. The host started collecting after USB was already
connected, so there is no USB-to-ready measurement for this run. This single
pass differs from the repeated 32 MHz cold-start rejection. More paired
reboots are needed to determine whether the clock accounts for the difference.
See the [reboot trace](../../docs/benchmarks/phase1-startup-profile-16mhz-reboot.json).

A second physical cold boot at 16 MHz also passed on the first full open.
Ready arrived at 37.436 seconds of device uptime with exactly the same
974,136 mapped reads as the 91.295-second run. Journal scan took 8.947 seconds,
forward validation 6.989 seconds, reverse validation 9.179 seconds, and
catalog selection plus live journal recovery 10.815 seconds. Both roots
validated and all 233 lookups passed, with all 32 dictionaries and 17 free
blocks. Keep both timings as the baseline for the DMA candidate.
See the [second cold-boot trace](../../docs/benchmarks/phase1-startup-profile-16mhz-cold-02.json).


The next timing candidate appends `phase1-boot-dma.conf` to the same left
profile build. During catalog validation it fills the existing 256-byte QSPI
bounce buffer with DMA and serves nearby reads from it. The build also uses
Zephyr's table-driven IEEE CRC32. It still runs the original integrity checks
and live journal recovery. In this build the trace's `dma_reads` count during
`dma_read_ahead` and validation is the number of physical page fills.

Compare request volume against the same precached-base fixture on the host:

```sh
c++ -std=c++20 -O2 -Itools/tests -Itools/storage \
  tools/bench/phase1_startup_reads.cc -o build/phase1-startup-reads
build/phase1-startup-reads build/phase1/loaded-fixture/simulated-pool.bin
```

The full-pool host open issued 974,018 direct requests for 22,137,506 bytes,
versus 213,430 DMA page fills for 54,638,080 bytes. Both selected generation 2,
recovered 17 tail entries, performed zero writes, and refused a corrupted
forward index. The request count and transferred bytes help size the next
hardware experiment. Neither measures latency, and the candidate still needs
a comparison on hardware. The 16 MHz candidate was then flashed and tested.
It reached ready in 41.4 seconds from USB after UF2, versus the 37.0-second
post-UF2 control. On a physical cold start, flash reported ready at 44.0 seconds
of device uptime, versus 37.4 and 91.3 seconds for the two 16 MHz controls. The
host USB-to-ready interval was 39.1 seconds. The candidate completed both boots
on the first open and recorded 213,443 DMA page fills each time. On the
physical run, the forward and reverse index passes took 23.5 seconds combined,
versus 16.2 seconds in the faster control. Both roots validated, and all 233
fixture lookups passed with 32 dictionaries loaded and 17 free blocks. The
candidate does not establish a boot-time improvement or meet the 10-second
full-pool target. See the [post-UF2 trace](../../docs/benchmarks/phase1-startup-profile-dma-ahead-after-uf2.json),
[cold trace](../../docs/benchmarks/phase1-startup-profile-dma-ahead-cold.json),
and [lookup results](../../docs/benchmarks/phase1-startup-profile-dma-ahead-lookups.json).

The separate recovery-reuse candidate appends `phase1-boot-reuse.conf` to the
16 MHz profile build and uses mapped QSPI. It constructs live recovery state
while the validator performs the full journal scan. After both indexes pass,
the selected catalog can attach that state if its payload matches exactly.
The existing recovery path still handles a different selected payload or a
root whose live tail cannot be staged. In the simulated full pool this variant
reduced mapped requests from 974,018 to 813,897 and bytes from 22,137,506 to
16,943,926. The post-UF2 hardware run reached ready in 31.9 seconds from USB,
versus 37.0 for the mapped 16 MHz control. It recorded 814,015 mapped reads.
The journal scan and recovery state construction together took 12.8 seconds.
The work between root validation and catalog ready took 15 milliseconds,
versus 10.8 seconds in the faster cold control. Both roots validated, all 233
fixture lookups passed, and the board retained 32 dictionaries and 17 free
blocks. See the
[post-UF2 trace](../../docs/benchmarks/phase1-startup-profile-reuse-recovery-after-uf2.json)
and [lookup results](../../docs/benchmarks/phase1-startup-profile-reuse-recovery-lookups.json).

On the next user-reported reboot, the candidate reached ready on the first
open at 32.675 seconds of device uptime, versus the 37.436- and 91.295-second
mapped 16 MHz controls. The journal scan took 12.789 seconds, the index passes
took 18.333 seconds combined, and catalog selection after validation took
14 milliseconds. Both roots validated, and all 233 lookups passed with 32
dictionaries and 17 blocks free. The recorder attached after USB enumeration,
so no USB-to-ready interval was measured. See the
[reboot trace](../../docs/benchmarks/phase1-startup-profile-reuse-recovery-reboot.json).

The next two 16 MHz comparison builds keep recovery reuse enabled. The first
adds `phase1-boot-index.conf` to batch index record key reads and reuse the
previous translation prefix in the reverse pass. The second adds
`phase1-boot-journal-dma.conf` to use DMA page fills only during the journal
scan. Both still run extent CRCs and complete index ordering checks. The
host fixture benchmark above reports these results, with zero flash writes
and the same rejection of a corrupted forward index in each build.

| Configuration | Read requests or page fills | Bytes |
| --- | ---: | ---: |
| Reused recovery | 813,897 | 16,943,926 |
| Batched index reads | 413,787 | 15,263,696 |
| Batched index reads and journal DMA | 274,705 | 15,558,552 |







### 64 MiB hardware results

- The Boardsource pool used 1,006 of 1,023 blocks, with 17 contiguous
  blocks free. It held 32 dictionaries and 80,032 checkpoint records.
- On the instrumented boot, validation traversed both catalog copies
  and finished by 146 seconds of uptime. The earlier seven-minute
  loading stall remains unexplained.
- The everyday 32-slot build from `d8136ea` at 32 MHz reopened the same
  pool 68 seconds after its USB console became reachable following a UF2
  update. The catalog matched the fixture byte for byte, all 233 lookups
  passed, and `KAT` returned `cat`.
- The 32 MHz everyday build with matching-catalog validation reuse (`fe11123`)
  reached Javelin ready 38.8 seconds after its USB console appeared following
  a UF2 update. This single run reopened generation 2 with a full validation,
  32 dictionaries, 17 live tail entries, and 17 free blocks. The catalog matched
  the fixture byte for byte, and all 233 fixture lookups passed, including the
  full-stack misses. The board was left on this firmware with the pool intact.
- Using injected chords and USB capture, the 44-stroke prose burst passed
  at 349.90 WPM. The completed 300 WPM rerun processed all 1,400 strokes in
  order with zero input overflows. It missed one completion deadline and
  the host received one extra character.

On the Boardsource left, post-UF2 USB-to-ready went from 31.9 seconds with
recovery reuse to 30.5 seconds with batched index reads and 26.6 seconds with
journal-only DMA added. The combined build's physical off/on still took
63.8 seconds from boot and 60.0 seconds from USB. The combined build issued
253,307 mapped reads and 21,516 DMA page fills in both runs. Journal validation
took 12.4 and 13.0 seconds. The mapped index passes grew from 13.6 to 49.2
seconds on the cold run. The cold run reopened generation 2 on the first
try, the catalog matched the original fixture, and all 233 lookups passed.
The layout-map command timed out, so free blocks were not measured in this run.
See the [index trace](../../docs/benchmarks/phase1-startup-profile-index-after-uf2.json),
[combined post-UF2 trace](../../docs/benchmarks/phase1-startup-profile-index-dma-after-uf2.json),
[cold trace](../../docs/benchmarks/phase1-startup-profile-index-dma-cold.json), and
[lookup results](../../docs/benchmarks/phase1-startup-profile-index-dma-lookups.json).

The full-pool ceiling is now 20 seconds from power-on to Javelin ready. The
next comparison returns to 32 MHz and appends `phase1-boot-hfxo.conf` to the
combined configuration. It holds Zephyr's high-frequency crystal request
through QSPI bring-up and validation, then releases it. Nordic documents that
switching the high-frequency clock source during QSPI can corrupt transfers.
This is a candidate explanation for the differing mapped and DMA CRCs seen
at 32 MHz. The build also uses the table-driven version of the same IEEE
CRC32, with all validation still enabled. The trace records `hfxo_held`
before QSPI startup. Time and verify the full pool across physical cold starts
before qualifying this configuration.
See [Nordic erratum 244](https://docs.nordicsemi.com/r/bundle/errata_nrf52840_rev3/page/err/nrf52840/rev3/latest/anomaly_840_244.html).

The first 32 MHz lab build timed out while waiting for Zephyr's clock-ready
notification. It stopped before any flash read. The revised check holds the
same clock-manager reservation, verifies the oscillator through Nordic's
clock status, and falls back to the normal validated open on timeout.
See the [initial clock-request trace](../../docs/benchmarks/phase1-startup-profile-hfxo-request-timeout.json).

The revised 32 MHz crystal-clock candidate confirmed HFXO before flash
startup. It reached flash ready at 22.990 seconds of uptime after UF2 and
22.957 seconds after a physical off/on. The journal scan ran in 9.60 and 9.59
seconds, and the mapped index passes in 11.96 and 11.95 seconds. The cold
console first reported Native READY 21.533 seconds after USB enumeration. The
initial verification reply was not valid JSON, so the attempt log retains
that host-side failure. Retrying separately confirmed generation 2, a
byte-identical catalog, 32 dictionaries, 17 free blocks, and all 233 fixture
lookups. The candidate passed this cold-open integrity check and exceeded the
20-second ceiling by 2.957 seconds. One cold boot does not qualify the clock
workaround. See the [post-UF2 trace](../../docs/benchmarks/phase1-startup-profile-hfxo-after-uf2.json),
[cold trace](../../docs/benchmarks/phase1-startup-profile-hfxo-cold.json), and
[verification results](../../docs/benchmarks/phase1-startup-profile-hfxo-lookups.json).

The next 32 MHz build adds `phase1-boot-journal-blocks.conf`. The sequential
journal scan borrows the existing 2 KiB export buffer while the flash lock is
held and no export is in progress. The fixture run reduced transactions in the
combined scan from 274,705 to 255,949 while increasing bytes transferred from
15,558,552 to 15,702,936. The same change batches partial-word copies from
mapped flash while retaining the aligned loads and barriers. These numbers
measure requests, not cold-boot time.

On the board, the 2 KiB build stayed at 32 MHz and reached flash ready at
21.717 seconds of device uptime after UF2 and 57.987 seconds after physical
power-off. It confirmed HFXO on both boots. The journal scan took 8.741 and
8.845 seconds and used 2,760 DMA fills on both. The mapped index passes varied
from 11.526 to 47.563 seconds with identical read counts. On the cold run,
the catalog matched the fixture byte for byte and all 233 lookups passed.
The layout-map query timed out. See the
[post-UF2 trace](../../docs/benchmarks/phase1-startup-profile-hfxo-blocks-after-uf2.json),
[cold trace](../../docs/benchmarks/phase1-startup-profile-hfxo-blocks-cold.json),
and [lookup results](../../docs/benchmarks/phase1-startup-profile-hfxo-blocks-lookups.json).

For an index-transport comparison, append `phase1-boot-index-dma.conf` to
that build. It keeps the 2 KiB DMA journal scan and substitutes 256-byte DMA
fills for mapped reads during both index passes. Extent validation and normal
dictionary access retain their existing read paths. The host run used 133,400
transactions for 38,984,968 bytes and still rejected a corrupt forward index.

The 32 MHz DMA-index build passed both hardware starts. Flash was ready at
24.268 seconds of device uptime after UF2 and 24.221 seconds after physical
power-off. The cold USB-to-ready interval was 19.943 seconds. Both runs
confirmed HFXO and recorded 130,278 DMA fills and 3,240 mapped reads. The
index passes took 14.096 and 14.105 seconds, compared with 11.526 and
47.563 seconds with mapped index reads in the previous build. The cold
run reopened on the first try, matched the original catalog byte for byte,
passed all 233 lookups, and retained 32 dictionaries and 17 free blocks.
The 20-second power-on ceiling remains open. See the
[post-UF2 trace](../../docs/benchmarks/phase1-startup-profile-hfxo-index-dma-after-uf2.json),
[cold trace](../../docs/benchmarks/phase1-startup-profile-hfxo-index-dma-cold.json), and
[lookup results](../../docs/benchmarks/phase1-startup-profile-hfxo-index-dma-lookups.json).

### 16 MiB runtime loss

The USB console reported a 255-segment pool and `NATIVE2 UNPROVISIONED 3`
while Javelin showed No Dict. The retained trace shows three successful
opens within one boot. The latest completed at 1,116,524 ms of device
uptime. The console later reported that dictionary flash was unavailable.
This captures loss after a successful open, with the original fault site
still unknown. See the [live trace](../../docs/benchmarks/phase1-16mib-live-no-dict.json).

The reliability candidate resets the background CRC scan state when the
store closes or fully reopens. A fault on a previously mapped store asks
the flash worker for one verified reopen. The worker waits for read sessions
and pending flash operations to finish before power-cycling the flash.
The candidate records background scrub failures and runtime flash failures
in the profile so the next reproduction can identify the failing path.

The recovery candidate was flashed on the same 16 MiB left half at 32 MHz.
The original generation 3 opened and stayed ready during a 75-second USB
observation. Both enabled personal translations matched the stored entries.
The full open checked the bases, so this run did not exercise the early
background scan used after a trusted-base open.
See the [post-UF2 observation](../../docs/benchmarks/phase1-16mib-recovery-after-uf2.json).

After physically switching the left half off and back on, the dictionary
opened at 1.092 seconds of device uptime. At 103.938 seconds the trace
recorded a same-boot resume after external flash idle power-down. The
flash became ready 52 ms after that resume began. Both personal entries
still resolved, with no recorded scrub or runtime flash fault. The trace
records scan errors only, and the scan can wait while flash is suspended.
The test verified USB idle resume. A Bluetooth deep-sleep wake remains
unverified. See the [cold trace](../../docs/benchmarks/phase1-16mib-recovery-cold.json).

On the Bluetooth reproduction build, read `native_install boot-profile <index>`
over USB before resetting the left half. `lookup_outline_error` and
`lookup_text_error` carry the Native `LiveResult`. `resume_probe_error` and
`scrub_read_error` identify the affected flash addresses. `scrub_crc_error`
is followed by the expected and observed checksums. `qspi_unsupported_jedec`
records the full chip ID for a flash that the firmware rejected at startup.

### Full base checksum comparison

On the 64 MiB fixture, the previous physical cold boot reached ready at
24.221 seconds with saved base checksums. A later diagnostic boot after UF2
reached ready at 53.981 seconds and spent 31.400 seconds in extent validation
with base trust unavailable. The fixture has 31 base extents totaling
58,075,492 bytes. An offline scan in 2 KiB chunks matched every catalog CRC,
with 28,369 chunks compared with 226,861 at 256 bytes.

To measure full base verification on both builds, add
`CONFIG_ZMK_STENO_SQUID_BOOT_FORCE_BASE_CRC=y` to the profiled 32 MHz
DMA-index configuration above. Then add
`CONFIG_ZMK_STENO_SQUID_BOOT_BASE_DMA=y` for the second build. The second
build uses the same CRC and 2 KiB of existing scratch space for DMA. Compare
`extent_checks` to `journal_scan` in both traces and verify the same catalog
and fixture lookups. Use the normal build for trusted-base timings.

### Distinct catalog roots

The 32 MHz 64 MiB fixture took 80.068 seconds from power-on with two
distinct valid roots. A journal recovery pass after root validation alone
took 28.458 seconds and 160,480 mapped reads. The firmware now validates
the newer root last so it can reuse its staged journal state. The next
physical cold boot reached ready at 41.835 seconds with zero reads between
the last root validation and catalog selection. All 233 fixture probes
behaved as expected for the current enable flags. Both root validation
passes still ran. See the [baseline](../../docs/benchmarks/phase1-64mib-distinct-catalog-cold.json)
and [cold retest](../../docs/benchmarks/phase1-64mib-newest-last-cold.json).

When complete catalog payloads differ only in valid dictionary enable flags,
the profiled boot now validates the newest root and reuses its journal/index
validation for the other root. Both committed payload CRCs are checked, and
the comparison includes all dictionary metadata and extent bytes outside the
enable field. The 32 MHz fixture took 24.296 seconds after flashing and
28.982 seconds after a physical power cycle. Both measured one validation
pass and all 233 probes matched the current dictionary settings.
See the [post-UF2 trace](../../docs/benchmarks/phase1-64mib-shared-flags-after-uf2.json)
and [physical cold trace](../../docs/benchmarks/phase1-64mib-shared-flags-cold.json).

### 512-byte index DMA pages

`CONFIG_ZMK_STENO_SQUID_BOOT_INDEX_WIDE_PAGE=y` changes only the index
cache from seven 256-byte pages to three 512-byte pages in the same scratch
buffer. On the host fixture, total validation read requests fell from
127,135 to 110,207 and bytes transferred rose from 37,381,128 to 59,754,760.
Both host runs still rejected a corrupt forward index.

The 32 MHz hardware took 26.311 seconds after UF2 and 26.295 seconds after
physical power-off. Both boots validated the generation 3 catalog and got
all 233 expected lookup results. The 256-byte build took 24.296 and
28.982 seconds respectively. The two comparisons point in opposite
directions, so the wider page remains an opt-in experiment. See the
[post-UF2 trace](../../docs/benchmarks/phase1-64mib-wide-index-after-uf2.json)
and [cold trace](../../docs/benchmarks/phase1-64mib-wide-index-cold.json).

### Direct forward index headers

`CONFIG_ZMK_STENO_SQUID_BOOT_INDEX_DIRECT_KEYS=y` reads each aligned
44-byte forward key header directly into RAM. Remaining strokes and reverse
keys use the existing read path. Catalog, record and index validation stay
enabled. With 512-byte cached index pages, the host fixture fell from
110,207 reads and 59,754,760 bytes to 99,710 reads and 16,925,320 bytes.
The validator still rejected a corrupt forward index.

On the 64 MiB fixture at 32 MHz, the after-UF2 run took 19.431 seconds.
The forward pass took 5.065 seconds and 80,658 DMA transactions, compared
with 9.680 seconds and 91,155 in the earlier cached run. All 233 probes
behaved as expected. See the
[post-UF2 trace](../../docs/benchmarks/phase1-64mib-direct-keys-after-uf2.json).

The physical cold boot reached ready in 19.352 seconds with saved base
checksums, versus 26.295 seconds for the prior 512-byte cache build. The
forward pass took 5.059 seconds and all 233 probes behaved as expected.
The first USB response after ready could not be parsed, so the verifier
retried and confirmed the generation 3 catalog and all lookups. The device
trace supplies the time from power-on. See the
[physical cold trace](../../docs/benchmarks/phase1-64mib-direct-keys-cold.json).

### Native runtime speed and dictionary selection

`CONFIG_ZMK_STENO_SQUID_BOOT_RUNTIME_SPEED=y` builds only the Native
runtime translation unit with `-O2`. At 32 MHz the board reached ready
in 17.917 seconds after UF2 and 18.130 seconds after a physical power
cycle with saved base checksums. All 233 fixture probes passed. The
latest full-base checksum comparison images have been built and still
need device timings. See the [cold trace](../../docs/benchmarks/phase1-64mib-native-o2-cold.json).

The checksum cache can now hold every base plus both indexes in the
active catalog and avoids inserting duplicate entries. On the full
fixture, enabling a disabled synthetic dictionary took 0.310 seconds
and restoring its original flag took 0.313 seconds. The check verified
all original selection flags and a representative translation. See
[dictionary selection timing](../../docs/benchmarks/phase1-64mib-selection-save.json).

### Full checksums with 2 KiB base DMA

The 32 MHz build with direct forward keys and `-O2` was tested with both
`CONFIG_ZMK_STENO_SQUID_BOOT_FORCE_BASE_CRC=y` and
`CONFIG_ZMK_STENO_SQUID_BOOT_BASE_DMA=y`. It took 47.272 seconds after UF2
and 51.527 seconds after a physical power cycle. Extent validation took
28.627 and 30.120 seconds respectively. Both checks opened generation 6
with 32 dictionaries and passed all 233 probes. The 18.130-second baseline
used saved base checksums. These runs characterize the forced-checksum path.
A paired forced mapped read was not run, so the DMA speedup is unmeasured.
See the [post-UF2 trace](../../docs/benchmarks/phase1-64mib-full-checksum-dma-after-uf2.json)
and [cold trace](../../docs/benchmarks/phase1-64mib-full-checksum-dma-cold.json).

With the byte-table CRC on the same 2 KiB DMA path, the 32 MHz fixture
reached ready in 36.164 seconds after UF2 and 36.507 seconds after physical
power-off. Extent validation took 18.901 and 19.047 seconds respectively.
Both runs reopened generation 6 with all 32 dictionaries and passed all
233 lookup probes. See the [post-UF2 trace](../../docs/benchmarks/phase1-64mib-fast-checksum-dma-after-uf2.json)
and [cold trace](../../docs/benchmarks/phase1-64mib-fast-checksum-dma-cold.json).

### Index validation timing

`CONFIG_ZMK_STENO_SQUID_BOOT_INDEX_TIMING=y` samples one index entry per
64, rotating the position within each group. The boot trace records
`index_timer_hz`, sample counts and elapsed ticks for fetching and decoding
journal keys, reading reverse text prefixes, and comparing index order.
Ordering includes any reads for text past the cached prefix. Estimate the
time for a category by dividing its ticks by the timer frequency and
multiplying by the entry count divided by the sample count. The full stage
time also includes index address reads and loop overhead.

`CONFIG_ZMK_STENO_SQUID_BOOT_JOURNAL_RECORD_BATCH=y` reads up to 68 bytes
within a journal segment during staged startup recovery. It uses the same
header, payload CRC, and UTF-8 checks. Longer records retain the streamed
read path. In the direct-forward-key host case, compiling the benchmark with
and without this option changed journal requests from 160,598 to 80,549.
The 256-byte index-cache comparison went from 110,920 to 110,922 total
physical reads. The experiment reduces software read calls. Its hardware
timing remains unmeasured.

The 32 MHz build combining journal record batching and two reusable index
key slots reached ready in 12.754 seconds after UF2 and 12.682 seconds from
physical power-on. Each run used saved base checksums and passed all 233
fixture probes. On the physical run, journal recovery took 5.108 seconds,
forward validation 2.564 seconds, and reverse validation 3.484 seconds.
The previous physical result was 17.529 seconds. These are bundle results.
See the [physical cold trace](../../docs/benchmarks/phase1-64mib-startup-bundle-cold.json).
