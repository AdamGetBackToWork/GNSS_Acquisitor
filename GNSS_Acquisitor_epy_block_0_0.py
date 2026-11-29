import numpy as np
from gnuradio import gr

NUM_OF_PRN = 33
F_NOT_FOUND = -100000


class blk(gr.sync_block):

    def __init__(self):
        gr.sync_block.__init__(
            self,
            name='Code Delay Print',
            in_sig=[(np.float32, NUM_OF_PRN)],
            out_sig=None
        )

    def work(self, input_items, output_items):

        delay_vector = input_items[0][0]

        for prn in range(1, NUM_OF_PRN):
            if delay_vector[prn] != F_NOT_FOUND:
                print(f"PRN: {prn} - Delay: {delay_vector[prn]:.1f} chips")

        return len(input_items[0])
