import numpy as np
from gnuradio import gr

NUM_OF_PRN = 33
F_NOT_FOUND = -100000

class blk(gr.sync_block):

    def __init__(self):
        gr.sync_block.__init__(
            self,
            name='Print Acquisition Stats - Step 1',
            in_sig=[(np.float32, NUM_OF_PRN)] * 3,
            out_sig=None
        )
        self.trigger = 0

    def work(self, input_items, output_items):

        doppler_vector = input_items[0][0]
        delay_vector   = input_items[1][0]
        ratio_vector   = input_items[2][0]

        found_prns = []

        if self.trigger == 0:
            # List found PRNs:
            for prn in range(1, NUM_OF_PRN):
                if doppler_vector[prn] != F_NOT_FOUND:
                    found_prns.append(prn)
            
            # Print found PRNs:
            print(f"\nSTEP 1 | Acquired PRNs: {found_prns}\n")
            
            # Print acquisition stats with coherent spacing
            print("Acquisition stats:")
            for prn in found_prns:
                print(
                    f"PRN: {prn:2d} | "
                    f"Doppler: {doppler_vector[prn]:7.1f} Hz | "
                    f"Delay: {delay_vector[prn]:7.1f} samples | "
                    f"Ratio: {ratio_vector[prn]:7.1f}"
                )
            
            self.trigger = 1

        return len(input_items[0])
