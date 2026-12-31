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

# Initial parameter values - to be overwritten by grc simulation parameters
SAMPLING_FREQ = 25e6
DOPPLER_STEP  = 500.0
DOPPLER_MAX   = 5000.0
SKIP_MS       = 0
ACQ_ALFA      = 10
ACQ_AVG_WIN   = 10
NUM_OF_PRN    = 33      # 33 to match PRN indexing, first PRN (0) is therefore not used
F_NOT_FOUND   = -100000
COUNT_MAX     = 100

# --------------------------------------------------------------------------
# Acquisition DSP
# --------------------------------------------------------------------------

# # Generate CA Codes of GPS
def ca_code(prn):
    """Generate the 1023-chip GPS C/A code for a PRN (1..32) as +/-1 floats."""
    first_tap, second_tap = G2_TAPS[prn]
    g1_register = [1] * 10
    g2_register = [1] * 10
    code_bits = np.empty(CA_LEN, dtype=np.int8)

    for chip_number in range(CA_LEN):
        code_bits[chip_number] = (g1_register[9] ^ g2_register[first_tap - 1] ^ g2_register[second_tap - 1])

        g1_feedback = g1_register[2] ^ g1_register[9]
        g2_feedback = (g2_register[1] ^ g2_register[2] ^ g2_register[5] ^ g2_register[7] ^ g2_register[8] ^ g2_register[9])

        g1_register = [g1_feedback] + g1_register[:-1]
        g2_register = [g2_feedback] + g2_register[:-1]

    return (1 - 2 * code_bits).astype(np.float32)   # bit 0 -> +1, bit 1 -> -1

# # Resample the CA code to the specific f_s
# note - this version doesnt perform any anti-aliasing filtering, which from my estimation is fine for 25e6Hz
# if the input signal fs goes down to 2 or 4 MHz, then anti-aliasing filter should be implemented
def resample_code(chips, sampling_freq):
    """Resample one 1 ms code period to sampling_freq by holding each chip."""
    samples_per_code = int(round(sampling_freq * CODE_PERIOD_S))
    chip_index = (np.arange(samples_per_code) * CA_LEN) // samples_per_code
    return chips[chip_index]

def acquire(signal, prn, self):

    """Search one PRN in one 1 ms block of samples.

    Must return a dict with:
        "doppler_hz":    estimated Doppler
        "delay_samples": estimated delay (same convention as make_test_signal)
        "peak":          peak value
        "noise":         your noise estimate (mean outside the peak window)
        "ratio":         peak / noise
    """
    # Initial values - impossible to obtain through acqusition search space, treated as flags.
    result = {"doppler_hz": F_NOT_FOUND, "delay_samples": F_NOT_FOUND, "peak": 0, "noise": 0, "ratio": F_NOT_FOUND}

    t_step = np.arange(len(signal)) / self.sampling_freq

    code = ca_code(prn)
    code = resample_code(code, self.sampling_freq)
    code_fft_conj = np.conjugate(np.fft.fft(code))

    half_win = self.acq_avg_win // 2

    for tested_doppler in np.arange(-self.doppler_max, self.doppler_max + self.doppler_step, self.doppler_step):

        shifted_signal = signal * np.exp(-1j * 2 * math.pi * tested_doppler * t_step)

        corr_vals = abs(np.fft.ifft(np.fft.fft(shifted_signal) * code_fft_conj))
        
        local_max_corr_val = max(corr_vals)
        max_idx = np.argmax(corr_vals)
        indices = np.arange(len(corr_vals))

        mask = (indices >= 1) & ((indices < max_idx - half_win) | (indices >= max_idx + half_win))
        local_avg_corr_val = np.mean(corr_vals[mask])

        if (local_max_corr_val > result["peak"]) and (local_max_corr_val > self.acq_alfa * local_avg_corr_val) :
                result["peak"] = local_max_corr_val
                result["noise"] = local_avg_corr_val
                result["ratio"] = local_max_corr_val / local_avg_corr_val
                result["doppler_hz"] = tested_doppler
                result["delay_samples"] = max_idx

    return result


class blk(gr.sync_block):

    def __init__(self, sampling_freq = SAMPLING_FREQ, doppler_step = DOPPLER_STEP, 
                doppler_max = DOPPLER_MAX, skip_ms = SKIP_MS, 
                acq_alfa = ACQ_ALFA, acq_avg_win = ACQ_AVG_WIN, count_max = COUNT_MAX): 
        """arguments to this function show up as parameters in GRC"""
        gr.sync_block.__init__(
            self,
            name='GPS Acquisitor - Step 1',
            in_sig=[(np.complex64, int(sampling_freq * 1e-3))],
            # out_sig=[(np.float32, NUM_OF_PRN)] * 3
            out_sig=[(np.float32, NUM_OF_PRN)] * 3 + [np.float32]       # + time_ms
        )

        self.sampling_freq = sampling_freq
        self.doppler_step  = doppler_step
        self.doppler_max   = doppler_max
        self.acq_alfa      = acq_alfa
        self.acq_avg_win   = acq_avg_win

        self.doppler_vector = np.zeros(NUM_OF_PRN)
        self.delay_vector = np.zeros(NUM_OF_PRN)
        self.ratio_vector = np.zeros(NUM_OF_PRN)

        self.counter = 0
        self.count_max = count_max
        self.trigger = 0

        self.acq_time_ms = 0.0


    def work(self, input_items, output_items):

        n_vectors = len(input_items[0])
        signal = input_items[0][-1]
        found_prns = []

        if self.trigger == 0:

            start = time.perf_counter()

            for prn in range(NUM_OF_PRN):
                if prn != 0:
                    result = acquire(signal, prn, self)
                    self.doppler_vector[prn] = result["doppler_hz"]
                    self.delay_vector[prn] = result["delay_samples"]
                    self.ratio_vector[prn] = max(result["ratio"], 0)
                else:
                    self.doppler_vector[prn] = F_NOT_FOUND
                    self.delay_vector[prn]   = F_NOT_FOUND
                    self.ratio_vector[prn]   = F_NOT_FOUND

            self.acq_time_ms = (time.perf_counter() - start) * 1e3
            print(f"STEP 1 | coarse acquisition took {self.acq_time_ms / 1e3:.1f} s")

            self.trigger = 1

        # fill every output row, so no stale data goes downstream
        output_items[0][:n_vectors, :] = self.doppler_vector
        output_items[1][:n_vectors, :] = self.delay_vector
        output_items[2][:n_vectors, :] = self.ratio_vector 
        output_items[3][:n_vectors] = self.acq_time_ms

        return n_vectors
