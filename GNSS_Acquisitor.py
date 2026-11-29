#!/usr/bin/env python3
# -*- coding: utf-8 -*-

#
# SPDX-License-Identifier: GPL-3.0
#
# GNU Radio Python Flow Graph
# Title: Not titled yet
# GNU Radio version: 3.10.12.0

from PyQt5 import Qt
from gnuradio import qtgui
from gnuradio import blocks
import pmt
from gnuradio import gr
from gnuradio.filter import firdes
from gnuradio.fft import window
import sys
import signal
from PyQt5 import Qt
from argparse import ArgumentParser
from gnuradio.eng_arg import eng_float, intx
from gnuradio import eng_notation
import GNSS_Acquisitor_epy_block_0 as epy_block_0  # embedded python block
import GNSS_Acquisitor_epy_block_1 as epy_block_1  # embedded python block
import sip
import threading



class GNSS_Acquisitor(gr.top_block, Qt.QWidget):

    def __init__(self):
        gr.top_block.__init__(self, "Not titled yet", catch_exceptions=True)
        Qt.QWidget.__init__(self)
        self.setWindowTitle("Not titled yet")
        qtgui.util.check_set_qss()
        try:
            self.setWindowIcon(Qt.QIcon.fromTheme('gnuradio-grc'))
        except BaseException as exc:
            print(f"Qt GUI: Could not set Icon: {str(exc)}", file=sys.stderr)
        self.top_scroll_layout = Qt.QVBoxLayout()
        self.setLayout(self.top_scroll_layout)
        self.top_scroll = Qt.QScrollArea()
        self.top_scroll.setFrameStyle(Qt.QFrame.NoFrame)
        self.top_scroll_layout.addWidget(self.top_scroll)
        self.top_scroll.setWidgetResizable(True)
        self.top_widget = Qt.QWidget()
        self.top_scroll.setWidget(self.top_widget)
        self.top_layout = Qt.QVBoxLayout(self.top_widget)
        self.top_grid_layout = Qt.QGridLayout()
        self.top_layout.addLayout(self.top_grid_layout)

        self.settings = Qt.QSettings("gnuradio/flowgraphs", "GNSS_Acquisitor")

        try:
            geometry = self.settings.value("geometry")
            if geometry:
                self.restoreGeometry(geometry)
        except BaseException as exc:
            print(f"Qt GUI: Could not restore geometry: {str(exc)}", file=sys.stderr)
        self.flowgraph_started = threading.Event()

        ##################################################
        # Variables
        ##################################################
        self.samp_rate = samp_rate = 25e6
        self.dopp_step = dopp_step = 500.0
        self.dopp_max = dopp_max = 5000.0
        self.code_step = code_step = 1

        ##################################################
        # Blocks
        ##################################################

        self.qtgui_number_sink_0_1_1 = qtgui.number_sink(
            gr.sizeof_float,
            0,
            qtgui.NUM_GRAPH_HORIZ,
            8,
            None # parent
        )
        self.qtgui_number_sink_0_1_1.set_update_time(0.10)
        self.qtgui_number_sink_0_1_1.set_title("")

        labels = ["PRN 25", "PRN 26", "PRN 27", "PRN 28", "PRN 29",
            "PRN 30", "PRN 31", "PRN 32", '', '']
        units = ['', '', '', '', '',
            '', '', '', '', '']
        colors = [("blue", "red"), ("blue", "red"), ("blue", "red"), ("blue", "red"), ("blue", "red"),
            ("blue", "red"), ("blue", "red"), ("blue", "red"), ("black", "black"), ("black", "black")]
        factor = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]

        for i in range(8):
            self.qtgui_number_sink_0_1_1.set_min(i, 0)
            self.qtgui_number_sink_0_1_1.set_max(i, 30)
            self.qtgui_number_sink_0_1_1.set_color(i, colors[i][0], colors[i][1])
            if len(labels[i]) == 0:
                self.qtgui_number_sink_0_1_1.set_label(i, "Data {0}".format(i))
            else:
                self.qtgui_number_sink_0_1_1.set_label(i, labels[i])
            self.qtgui_number_sink_0_1_1.set_unit(i, units[i])
            self.qtgui_number_sink_0_1_1.set_factor(i, factor[i])

        self.qtgui_number_sink_0_1_1.enable_autoscale(False)
        self._qtgui_number_sink_0_1_1_win = sip.wrapinstance(self.qtgui_number_sink_0_1_1.qwidget(), Qt.QWidget)
        self.top_grid_layout.addWidget(self._qtgui_number_sink_0_1_1_win, 0, 3, 1, 1)
        for r in range(0, 1):
            self.top_grid_layout.setRowStretch(r, 1)
        for c in range(3, 4):
            self.top_grid_layout.setColumnStretch(c, 1)
        self.qtgui_number_sink_0_1_0 = qtgui.number_sink(
            gr.sizeof_float,
            0,
            qtgui.NUM_GRAPH_HORIZ,
            8,
            None # parent
        )
        self.qtgui_number_sink_0_1_0.set_update_time(0.10)
        self.qtgui_number_sink_0_1_0.set_title("")

        labels = ["PRN 17", "PRN 18", "PRN 19", "PRN 20", "PRN 21",
            "PRN 22", "PRN 23", "PRN 24", '', '']
        units = ['', '', '', '', '',
            '', '', '', '', '']
        colors = [("blue", "red"), ("blue", "red"), ("blue", "red"), ("blue", "red"), ("blue", "red"),
            ("blue", "red"), ("blue", "red"), ("blue", "red"), ("black", "black"), ("black", "black")]
        factor = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]

        for i in range(8):
            self.qtgui_number_sink_0_1_0.set_min(i, 0)
            self.qtgui_number_sink_0_1_0.set_max(i, 30)
            self.qtgui_number_sink_0_1_0.set_color(i, colors[i][0], colors[i][1])
            if len(labels[i]) == 0:
                self.qtgui_number_sink_0_1_0.set_label(i, "Data {0}".format(i))
            else:
                self.qtgui_number_sink_0_1_0.set_label(i, labels[i])
            self.qtgui_number_sink_0_1_0.set_unit(i, units[i])
            self.qtgui_number_sink_0_1_0.set_factor(i, factor[i])

        self.qtgui_number_sink_0_1_0.enable_autoscale(False)
        self._qtgui_number_sink_0_1_0_win = sip.wrapinstance(self.qtgui_number_sink_0_1_0.qwidget(), Qt.QWidget)
        self.top_grid_layout.addWidget(self._qtgui_number_sink_0_1_0_win, 0, 2, 1, 1)
        for r in range(0, 1):
            self.top_grid_layout.setRowStretch(r, 1)
        for c in range(2, 3):
            self.top_grid_layout.setColumnStretch(c, 1)
        self.qtgui_number_sink_0_1 = qtgui.number_sink(
            gr.sizeof_float,
            0,
            qtgui.NUM_GRAPH_HORIZ,
            8,
            None # parent
        )
        self.qtgui_number_sink_0_1.set_update_time(0.10)
        self.qtgui_number_sink_0_1.set_title("")

        labels = ["PRN 9", "PRN 10", "PRN 11", "PRN 12", "PRN 13",
            "PRN 14", "PRN 15", "PRN 16", '', '']
        units = ['', '', '', '', '',
            '', '', '', '', '']
        colors = [("blue", "red"), ("blue", "red"), ("blue", "red"), ("blue", "red"), ("blue", "red"),
            ("blue", "red"), ("blue", "red"), ("blue", "red"), ("black", "black"), ("black", "black")]
        factor = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]

        for i in range(8):
            self.qtgui_number_sink_0_1.set_min(i, 0)
            self.qtgui_number_sink_0_1.set_max(i, 30)
            self.qtgui_number_sink_0_1.set_color(i, colors[i][0], colors[i][1])
            if len(labels[i]) == 0:
                self.qtgui_number_sink_0_1.set_label(i, "Data {0}".format(i))
            else:
                self.qtgui_number_sink_0_1.set_label(i, labels[i])
            self.qtgui_number_sink_0_1.set_unit(i, units[i])
            self.qtgui_number_sink_0_1.set_factor(i, factor[i])

        self.qtgui_number_sink_0_1.enable_autoscale(False)
        self._qtgui_number_sink_0_1_win = sip.wrapinstance(self.qtgui_number_sink_0_1.qwidget(), Qt.QWidget)
        self.top_grid_layout.addWidget(self._qtgui_number_sink_0_1_win, 0, 1, 1, 1)
        for r in range(0, 1):
            self.top_grid_layout.setRowStretch(r, 1)
        for c in range(1, 2):
            self.top_grid_layout.setColumnStretch(c, 1)
        self.qtgui_number_sink_0 = qtgui.number_sink(
            gr.sizeof_float,
            0,
            qtgui.NUM_GRAPH_HORIZ,
            8,
            None # parent
        )
        self.qtgui_number_sink_0.set_update_time(0.10)
        self.qtgui_number_sink_0.set_title("")

        labels = ["PRN 1", "PRN 2", "PRN 3", "PRN 4", "PRN 5",
            "PRN 6", "PRN 7", "PRN 8", '', '']
        units = ['', '', '', '', '',
            '', '', '', '', '']
        colors = [("blue", "red"), ("blue", "red"), ("blue", "red"), ("blue", "red"), ("black", "black"),
            ("blue", "red"), ("blue", "red"), ("blue", "red"), ("black", "black"), ("black", "black")]
        factor = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]

        for i in range(8):
            self.qtgui_number_sink_0.set_min(i, 0)
            self.qtgui_number_sink_0.set_max(i, 30)
            self.qtgui_number_sink_0.set_color(i, colors[i][0], colors[i][1])
            if len(labels[i]) == 0:
                self.qtgui_number_sink_0.set_label(i, "Data {0}".format(i))
            else:
                self.qtgui_number_sink_0.set_label(i, labels[i])
            self.qtgui_number_sink_0.set_unit(i, units[i])
            self.qtgui_number_sink_0.set_factor(i, factor[i])

        self.qtgui_number_sink_0.enable_autoscale(False)
        self._qtgui_number_sink_0_win = sip.wrapinstance(self.qtgui_number_sink_0.qwidget(), Qt.QWidget)
        self.top_grid_layout.addWidget(self._qtgui_number_sink_0_win, 0, 0, 1, 1)
        for r in range(0, 1):
            self.top_grid_layout.setRowStretch(r, 1)
        for c in range(0, 1):
            self.top_grid_layout.setColumnStretch(c, 1)
        self.epy_block_1 = epy_block_1.blk(sampling_freq=samp_rate, doppler_step=dopp_step, doppler_max=dopp_max, skip_ms=0, acq_alfa=5, acq_avg_win=10)
        self.epy_block_0 = epy_block_0.blk()
        self.blocks_vector_to_streams_0 = blocks.vector_to_streams(gr.sizeof_float*1, 33)
        self.blocks_stream_to_vector_0 = blocks.stream_to_vector(gr.sizeof_gr_complex*1, (int(samp_rate * 1e-3)))
        self.blocks_null_sink_0 = blocks.null_sink(gr.sizeof_float*1)
        self.blocks_interleaved_short_to_complex_1 = blocks.interleaved_short_to_complex(False, False,1.0)
        self.blocks_file_source_0 = blocks.file_source(gr.sizeof_short*1, '/Users/adam/Studia/MGR/SEM2/TRPZ/PRO/Test/L1_10s_skipped1000ms.iq', True, 0, 0)
        self.blocks_file_source_0.set_begin_tag(pmt.PMT_NIL)


        ##################################################
        # Connections
        ##################################################
        self.connect((self.blocks_file_source_0, 0), (self.blocks_interleaved_short_to_complex_1, 0))
        self.connect((self.blocks_interleaved_short_to_complex_1, 0), (self.blocks_stream_to_vector_0, 0))
        self.connect((self.blocks_stream_to_vector_0, 0), (self.epy_block_1, 0))
        self.connect((self.blocks_vector_to_streams_0, 0), (self.blocks_null_sink_0, 0))
        self.connect((self.blocks_vector_to_streams_0, 1), (self.qtgui_number_sink_0, 0))
        self.connect((self.blocks_vector_to_streams_0, 8), (self.qtgui_number_sink_0, 7))
        self.connect((self.blocks_vector_to_streams_0, 2), (self.qtgui_number_sink_0, 1))
        self.connect((self.blocks_vector_to_streams_0, 3), (self.qtgui_number_sink_0, 2))
        self.connect((self.blocks_vector_to_streams_0, 4), (self.qtgui_number_sink_0, 3))
        self.connect((self.blocks_vector_to_streams_0, 5), (self.qtgui_number_sink_0, 4))
        self.connect((self.blocks_vector_to_streams_0, 6), (self.qtgui_number_sink_0, 5))
        self.connect((self.blocks_vector_to_streams_0, 7), (self.qtgui_number_sink_0, 6))
        self.connect((self.blocks_vector_to_streams_0, 12), (self.qtgui_number_sink_0_1, 3))
        self.connect((self.blocks_vector_to_streams_0, 13), (self.qtgui_number_sink_0_1, 4))
        self.connect((self.blocks_vector_to_streams_0, 14), (self.qtgui_number_sink_0_1, 5))
        self.connect((self.blocks_vector_to_streams_0, 9), (self.qtgui_number_sink_0_1, 0))
        self.connect((self.blocks_vector_to_streams_0, 15), (self.qtgui_number_sink_0_1, 6))
        self.connect((self.blocks_vector_to_streams_0, 10), (self.qtgui_number_sink_0_1, 1))
        self.connect((self.blocks_vector_to_streams_0, 16), (self.qtgui_number_sink_0_1, 7))
        self.connect((self.blocks_vector_to_streams_0, 11), (self.qtgui_number_sink_0_1, 2))
        self.connect((self.blocks_vector_to_streams_0, 23), (self.qtgui_number_sink_0_1_0, 6))
        self.connect((self.blocks_vector_to_streams_0, 17), (self.qtgui_number_sink_0_1_0, 0))
        self.connect((self.blocks_vector_to_streams_0, 18), (self.qtgui_number_sink_0_1_0, 1))
        self.connect((self.blocks_vector_to_streams_0, 24), (self.qtgui_number_sink_0_1_0, 7))
        self.connect((self.blocks_vector_to_streams_0, 19), (self.qtgui_number_sink_0_1_0, 2))
        self.connect((self.blocks_vector_to_streams_0, 20), (self.qtgui_number_sink_0_1_0, 3))
        self.connect((self.blocks_vector_to_streams_0, 21), (self.qtgui_number_sink_0_1_0, 4))
        self.connect((self.blocks_vector_to_streams_0, 22), (self.qtgui_number_sink_0_1_0, 5))
        self.connect((self.blocks_vector_to_streams_0, 27), (self.qtgui_number_sink_0_1_1, 2))
        self.connect((self.blocks_vector_to_streams_0, 28), (self.qtgui_number_sink_0_1_1, 3))
        self.connect((self.blocks_vector_to_streams_0, 29), (self.qtgui_number_sink_0_1_1, 4))
        self.connect((self.blocks_vector_to_streams_0, 26), (self.qtgui_number_sink_0_1_1, 1))
        self.connect((self.blocks_vector_to_streams_0, 30), (self.qtgui_number_sink_0_1_1, 5))
        self.connect((self.blocks_vector_to_streams_0, 31), (self.qtgui_number_sink_0_1_1, 6))
        self.connect((self.blocks_vector_to_streams_0, 32), (self.qtgui_number_sink_0_1_1, 7))
        self.connect((self.blocks_vector_to_streams_0, 25), (self.qtgui_number_sink_0_1_1, 0))
        self.connect((self.epy_block_1, 2), (self.blocks_vector_to_streams_0, 0))
        self.connect((self.epy_block_1, 1), (self.epy_block_0, 1))
        self.connect((self.epy_block_1, 0), (self.epy_block_0, 0))


    def closeEvent(self, event):
        self.settings = Qt.QSettings("gnuradio/flowgraphs", "GNSS_Acquisitor")
        self.settings.setValue("geometry", self.saveGeometry())
        self.stop()
        self.wait()

        event.accept()

    def get_samp_rate(self):
        return self.samp_rate

    def set_samp_rate(self, samp_rate):
        self.samp_rate = samp_rate
        self.epy_block_1.sampling_freq = self.samp_rate

    def get_dopp_step(self):
        return self.dopp_step

    def set_dopp_step(self, dopp_step):
        self.dopp_step = dopp_step
        self.epy_block_1.doppler_step = self.dopp_step

    def get_dopp_max(self):
        return self.dopp_max

    def set_dopp_max(self, dopp_max):
        self.dopp_max = dopp_max
        self.epy_block_1.doppler_max = self.dopp_max

    def get_code_step(self):
        return self.code_step

    def set_code_step(self, code_step):
        self.code_step = code_step




def main(top_block_cls=GNSS_Acquisitor, options=None):

    qapp = Qt.QApplication(sys.argv)

    tb = top_block_cls()

    tb.start()
    tb.flowgraph_started.set()

    tb.show()

    def sig_handler(sig=None, frame=None):
        tb.stop()
        tb.wait()

        Qt.QApplication.quit()

    signal.signal(signal.SIGINT, sig_handler)
    signal.signal(signal.SIGTERM, sig_handler)

    timer = Qt.QTimer()
    timer.start(500)
    timer.timeout.connect(lambda: None)

    qapp.exec_()

if __name__ == '__main__':
    main()
