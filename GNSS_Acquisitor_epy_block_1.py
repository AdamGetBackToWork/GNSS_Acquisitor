import numpy as np
from gnuradio import gr
import math
import time

#  Constants
CA_RATE = 1.023e6
CA_LEN = 1023
CODE_PERIOD_S = CA_LEN / CA_RATE

# G2 phase selector taps (1-based stages) for PRN 1..32
G2_TAPS = {
    1: (2, 6), 2: (3, 7), 3: (4, 8), 4: (5, 9), 5: (1, 9), 6: (2, 10),
    7: (1, 8), 8: (2, 9), 9: (3, 10), 10: (2, 3), 11: (3, 4), 12: (5, 6),
    13: (6, 7), 14: (7, 8), 15: (8, 9), 16: (9, 10), 17: (1, 4), 18: (2, 5),
    19: (3, 6), 20: (4, 7), 21: (5, 8), 22: (6, 9), 23: (1, 3), 24: (4, 6),
    25: (5, 7), 26: (6, 8), 27: (7, 9), 28: (8, 10), 29: (1, 6), 30: (2, 7),
    31: (3, 8), 32: (4, 9),
}

SAMPLING_FREQ = 25e6
SKIP_MS       = 0
ACQ_ALFA      = 5
ACQ_AVG_WIN   = 10
DOPPLER_HALF  = 200.0   # Hz searched each side of the Step 1 Doppler
DOPPLER_STEP  = 100.0   # Hz
DELAY_HALF    = 30      # samples searched each side of the last delay
MAX_MISSES    = 3       # consecutive misses before searching all delays
NUM_OF_PRN    = 33
F_NOT_FOUND   = -100000


def ca_code(prn):
    """Generate the 1023-chip GPS C/A code for a PRN (1..32) as +/-1 floats."""
    first_tap, second_tap = G2_TAPS[prn]
    g1 = [1] * 10
    g2 = [1] * 10
    bits = np.empty(CA_LEN, dtype=np.int8)
    for i in range(CA_LEN):
        bits[i] = g1[9] ^ g2[first_tap - 1] ^ g2[second_tap - 1]
        fb1 = g1[2] ^ g1[9]
        fb2 = g2[1] ^ g2[2] ^ g2[5] ^ g2[7] ^ g2[8] ^ g2[9]
        g1 = [fb1] + g1[:-1]
        g2 = [fb2] + g2[:-1]
    return (1 - 2 * bits).astype(np.float32)


def resample_code(chips, sampling_freq):
    """Resample one 1 ms code period to sampling_freq by holding each chip."""
    n = int(round(sampling_freq * CODE_PERIOD_S))
    return chips[(np.arange(n) * CA_LEN) // n]


# --------------------------------------------------------------------------
# Assisted Acquisition DSP
# --------------------------------------------------------------------------

def circular_distance(n_samples, centre):
    """Distance of every delay from 'centre', wrapping around the code period."""
    indices = np.arange(n_samples)
    return np.abs((indices - centre + n_samples // 2) % n_samples - n_samples // 2)


def assisted_acquire(signal, prn, doppler, delay, search_all, self):
    """Search one PRN around a known Doppler and code delay in one 1 ms block.

    Returns a dict with:
        "doppler_hz":    estimated Doppler
        "delay_samples": estimated delay
        "peak":          peak value
        "noise":         noise estimate (mean outside the peak window)
        "ratio":         peak / noise
    """
    # Initial values - impossible to obtain through acqusition search space, treated as flags.
    result = {"doppler_hz": F_NOT_FOUND, "delay_samples": F_NOT_FOUND, "peak": 0, "noise": 0, "ratio": F_NOT_FOUND}

    t_step = np.arange(len(signal)) / self.sampling_freq

    code_fft_conj = self.code_fft_conj[prn]

    # Delays to look at: a window around the last one, or all of them if the PRN was lost
    if search_all:
        search_idx = np.arange(len(signal))
    else:
        search_idx = np.where(circular_distance(len(signal), int(delay)) <= self.delay_half)[0]

    # the correlation peak is about one chip wide to each side, keep it out of the noise
    guard = int(math.ceil(self.sampling_freq / CA_RATE))

    for tested_doppler in np.arange(doppler - self.doppler_half, doppler + self.doppler_half + self.doppler_step, self.doppler_step):

        shifted_signal = signal * np.exp(-1j * 2 * math.pi * tested_doppler * t_step)

        corr_vals = abs(np.fft.ifft(np.fft.fft(shifted_signal) * code_fft_conj))

        max_idx = search_idx[np.argmax(corr_vals[search_idx])]
        local_max_corr_val = corr_vals[max_idx]

        mask = circular_distance(len(corr_vals), max_idx) > guard
        local_avg_corr_val = np.mean(corr_vals[mask])

        if (local_max_corr_val > result["peak"]) and (local_max_corr_val > self.acq_alfa * local_avg_corr_val):
            result["peak"] = local_max_corr_val
            result["noise"] = local_avg_corr_val
            result["ratio"] = local_max_corr_val / local_avg_corr_val
            result["doppler_hz"] = tested_doppler
            result["delay_samples"] = max_idx

    return result


class blk(gr.sync_block):

    def __init__(self, sampling_freq = SAMPLING_FREQ, skip_ms = SKIP_MS,
                acq_alfa = ACQ_ALFA, acq_avg_win = ACQ_AVG_WIN,
                doppler_half = DOPPLER_HALF, doppler_step = DOPPLER_STEP,
                delay_half = DELAY_HALF, max_misses = MAX_MISSES):
        """arguments to this function show up as parameters in GRC"""
        gr.sync_block.__init__(
            self,
            name='GPS Acquisitor - Step 2',
            in_sig=[(np.complex64, int(sampling_freq * 1e-3)), (np.float32, NUM_OF_PRN), (np.float32, NUM_OF_PRN), (np.float32, NUM_OF_PRN)],
            # out_sig=[(np.float32, NUM_OF_PRN)] * 3
            out_sig=[(np.float32, NUM_OF_PRN)] * 3 + [np.float32] * 2 
        )

        self.sampling_freq = sampling_freq
        self.acq_alfa      = acq_alfa
        self.acq_avg_win   = acq_avg_win
        self.doppler_half  = doppler_half
        self.doppler_step  = doppler_step
        self.delay_half    = delay_half
        self.max_misses    = max_misses

        # CA codes never change, so generate them (and their FFT) only once
        self.code_fft_conj = {}
        for prn in range(1, NUM_OF_PRN):
            code = resample_code(ca_code(prn), self.sampling_freq)
            self.code_fft_conj[prn] = np.conjugate(np.fft.fft(code))

        # state kept between work() calls, this is what makes it track
        self.track_delay = np.full(NUM_OF_PRN, F_NOT_FOUND, dtype=float)
        self.miss_count  = np.zeros(NUM_OF_PRN, dtype=int)

        self.last_report = time.perf_counter()


    def work(self, input_items, output_items):

        start = time.perf_counter()

        n_vectors = len(input_items[0])
        signal = input_items[0][-1]
        coarse_doppler = input_items[1][-1]
        coarse_delay   = input_items[2][-1]

        doppler_vector = np.full(NUM_OF_PRN, F_NOT_FOUND, dtype=float)
        delay_vector   = np.full(NUM_OF_PRN, F_NOT_FOUND, dtype=float)
        ratio_vector   = np.zeros(NUM_OF_PRN)

        for prn in range(1, NUM_OF_PRN):
            if coarse_doppler[prn] == F_NOT_FOUND:
                continue

            if self.track_delay[prn] == F_NOT_FOUND:    # first time: take Step 1 delay
                self.track_delay[prn] = coarse_delay[prn]

            search_all = self.miss_count[prn] >= self.max_misses

            # Doppler window stays centred on Step 1, so it cannot wander off
            result = assisted_acquire(signal, prn, coarse_doppler[prn], self.track_delay[prn], search_all, self)

            # a data bit flip can wipe out one block, so try the previous one
            if result["ratio"] == F_NOT_FOUND and n_vectors > 1:
                result = assisted_acquire(input_items[0][-2], prn, coarse_doppler[prn], self.track_delay[prn], search_all, self)

            doppler_vector[prn] = coarse_doppler[prn]
            if result["ratio"] != F_NOT_FOUND:
                self.track_delay[prn] = result["delay_samples"]
                self.miss_count[prn]  = 0
                doppler_vector[prn]   = result["doppler_hz"]
            else:                                       # keep the last good delay
                self.miss_count[prn] += 1

            delay_vector[prn] = self.track_delay[prn]
            ratio_vector[prn] = max(result["ratio"], 0)
            # print("From STEP 2 - PRN: ", prn, " - Stats: ", doppler_vector[prn], delay_vector[prn], ratio_vector[prn])

        # fill every output row, so no stale data goes downstream
        output_items[0][:n_vectors, :] = doppler_vector
        output_items[1][:n_vectors, :] = delay_vector
        output_items[2][:n_vectors, :] = ratio_vector

        elapsed_ms = (time.perf_counter() - start) * 1e3
        signal_ms  = n_vectors * len(signal) / self.sampling_freq * 1e3
        load       = elapsed_ms / signal_ms
        output_items[3][:n_vectors] = elapsed_ms
        output_items[4][:n_vectors] = load

        if time.perf_counter() - self.last_report > 1.0:    # print once per second
            print(f"STEP 2 | {elapsed_ms:.1f} ms for {signal_ms:.0f} ms of signal | load {load:.2f}")
            self.last_report = time.perf_counter()

        return n_vectors